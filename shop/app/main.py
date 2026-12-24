import os

from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/health/live")
def check_live() -> dict[str, str]:
    # RELEASE DRILL: this bug is on purpose and only appears on Railway.
    if "RAILWAY_ENVIRONMENT_NAME" in os.environ:
        raise HTTPException(status_code=503, detail="Release drill")
    return {"status": "ok"}


@app.get("/version")
def get_version() -> dict[str, str]:
    # The Docker build sets COMMIT_SHA. On your own computer it is not set.
    return {"commit": os.getenv("COMMIT_SHA", "unknown")}
