from typing import Any

import pytest

from scripts import deploy


def answer_with(monkeypatch: pytest.MonkeyPatch, answers: list[Any]) -> None:
    """Replace Railway with a list of prepared answers."""
    remaining = iter(answers)
    monkeypatch.setattr(deploy, "call_railway", lambda *args: next(remaining))


def app_reports(monkeypatch: pytest.MonkeyPatch, health: str, commit: str) -> None:
    def fake_get_json(url: str) -> dict[str, str]:
        return {"commit": commit} if url.endswith("/version") else {"status": health}

    monkeypatch.setattr(deploy, "get_json", fake_get_json)


def test_find_service_picks_the_right_name(monkeypatch: pytest.MonkeyPatch) -> None:
    services = [
        {"node": {"serviceId": "s1", "serviceName": "other"}},
        {"node": {"serviceId": "s2", "serviceName": "shop"}},
    ]
    environment = {"environment": {"serviceInstances": {"edges": services}}}
    token = {"projectToken": {"environmentId": "env"}}

    answer_with(monkeypatch, [token, environment])
    assert deploy.find_service("shop") == ("env", "s2")

    answer_with(monkeypatch, [token, environment])
    with pytest.raises(deploy.DeployError, match="No service"):
        deploy.find_service("missing")


def test_wait_continues_until_success(monkeypatch: pytest.MonkeyPatch) -> None:
    answer_with(
        monkeypatch, [{"deployment": {"status": s}} for s in ("DEPLOYING", "SUCCESS")]
    )

    deploy.wait_for_deployment("d1", delay=0)


def test_wait_stops_when_the_app_crashes(monkeypatch: pytest.MonkeyPatch) -> None:
    answer_with(monkeypatch, [{"deployment": {"status": "CRASHED"}}])

    with pytest.raises(deploy.DeployError, match="CRASHED"):
        deploy.wait_for_deployment("d1", delay=0)


def test_smoke_test_passes_for_the_right_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_reports(monkeypatch, health="ok", commit="new")

    deploy.smoke_test("https://app.test", "new", attempts=1, delay=0)


@pytest.mark.parametrize(("health", "commit"), [("ok", "old"), ("broken", "new")])
def test_smoke_test_fails_for_a_bad_release(
    monkeypatch: pytest.MonkeyPatch, health: str, commit: str
) -> None:
    app_reports(monkeypatch, health, commit)

    with pytest.raises(deploy.DeployError, match="Smoke test failed"):
        deploy.smoke_test("https://app.test", "new", attempts=2, delay=0)
