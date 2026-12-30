"""Deploy one exact image to Railway, then check that it is really running.

Needs these environment variables:
  RAILWAY_TOKEN  a project token; it also decides staging or production
  SERVICE_NAME   the service name shown in Railway
  IMAGE          the full image address, including the tag
  COMMIT_SHA     the commit that /version must report
  APP_URL        the public address of the app
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any

API_URL = "https://backboard.railway.com/graphql/v2"
FAILED_STATUSES = {"CRASHED", "FAILED", "NEEDS_APPROVAL", "REMOVED", "SKIPPED"}


class DeployError(Exception):
    """The deployment did not work, so the pipeline must stop."""


def call_railway(query: str, variables: dict[str, Any] | None = None) -> Any:
    request = urllib.request.Request(
        API_URL,
        data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        headers={
            "Content-Type": "application/json",
            "Project-Access-Token": os.environ["RAILWAY_TOKEN"],
            "User-Agent": "crease-deploy",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.load(response)
    except urllib.error.HTTPError as error:
        raise DeployError(f"Railway answered HTTP {error.code}") from error
    except OSError as error:
        raise DeployError(f"Could not reach Railway: {error}") from error
    # Railway can report an error inside a normal 200 answer.
    if body.get("errors"):
        messages = "; ".join(e.get("message", "unknown") for e in body["errors"])
        raise DeployError(f"Railway refused the request: {messages}")
    return body["data"]


def find_service(service_name: str) -> tuple[str, str]:
    """Return the environment ID and service ID that the token can deploy to."""
    token = call_railway("query { projectToken { environmentId } }")["projectToken"]
    environment_id: str = token["environmentId"]
    data = call_railway(
        """query ($id: String!) { environment(id: $id) {
            serviceInstances { edges { node { serviceId serviceName } } }
        } }""",
        {"id": environment_id},
    )
    services = [
        edge["node"] for edge in data["environment"]["serviceInstances"]["edges"]
    ]
    for service in services:
        if service["serviceName"] == service_name:
            return environment_id, service["serviceId"]
    raise DeployError(f"No service called {service_name} in this environment")


def start_deployment(environment_id: str, service_id: str, image: str) -> str:
    target = {"environmentId": environment_id, "serviceId": service_id}
    call_railway(
        """mutation ($environmentId: String!, $serviceId: String!,
                     $input: ServiceInstanceUpdateInput!) {
            serviceInstanceUpdate(environmentId: $environmentId,
                                  serviceId: $serviceId, input: $input)
        }""",
        # With a health check, Railway keeps the old version if the new one won't start.
        {
            **target,
            "input": {
                "source": {"image": image},
                "healthcheckPath": "/health/live",
                # Update the database first. If this fails, the release stops.
                "preDeployCommand": ["alembic upgrade head"],
            },
        },
    )
    data = call_railway(
        """mutation ($environmentId: String!, $serviceId: String!) {
            serviceInstanceDeployV2(environmentId: $environmentId,
                                    serviceId: $serviceId)
        }""",
        target,
    )
    deployment_id: str = data["serviceInstanceDeployV2"]
    return deployment_id


def wait_for_deployment(
    deployment_id: str, attempts: int = 40, delay: float = 10
) -> None:
    for _ in range(attempts):
        data = call_railway(
            "query ($id: String!) { deployment(id: $id) { status } }",
            {"id": deployment_id},
        )
        status = data["deployment"]["status"]
        print(f"Railway status: {status}", flush=True)
        if status in {"SUCCESS", "SLEEPING"}:
            return
        if status in FAILED_STATUSES:
            raise DeployError(f"Deployment ended as {status}")
        time.sleep(delay)
    raise DeployError("Deployment took too long")


def get_json(url: str) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": "crease-deploy"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def smoke_test(app_url: str, commit: str, attempts: int = 12, delay: float = 5) -> None:
    """Pass only if the public app is healthy and runs the expected commit."""
    problem = "not checked"
    for _ in range(attempts):
        try:
            live = get_json(f"{app_url}/health/live")
            ready = get_json(f"{app_url}/health/ready")
            version = get_json(f"{app_url}/version")
            healthy = live == ready == {"status": "ok"}
            if healthy and version == {"commit": commit}:
                print(f"Smoke test passed: {app_url} runs {commit}")
                return
            problem = f"live={live}, ready={ready}, version={version}"
        except (OSError, ValueError) as error:
            problem = str(error)
        time.sleep(delay)
    raise DeployError(f"Smoke test failed for {app_url}: {problem}")


def main() -> None:
    environment_id, service_id = find_service(os.environ["SERVICE_NAME"])
    deployment_id = start_deployment(environment_id, service_id, os.environ["IMAGE"])
    wait_for_deployment(deployment_id)
    smoke_test(os.environ["APP_URL"], os.environ["COMMIT_SHA"])


if __name__ == "__main__":
    try:
        main()
    except DeployError as error:
        sys.exit(f"Deploy failed: {error}")
