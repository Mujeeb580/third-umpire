import os

from fastapi import FastAPI

app = FastAPI()


@app.get("/health/live")
def check_live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/version")
def get_version() -> dict[str, str]:
    # The Docker build sets COMMIT_SHA. On your own computer it is not set.
    return {"commit": os.getenv("COMMIT_SHA", "unknown")}
