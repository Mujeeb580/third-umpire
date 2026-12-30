import os

from fastapi import FastAPI, HTTPException

from app.database import is_database_ready

app = FastAPI()


@app.get("/health/live")
def check_live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
def check_ready() -> dict[str, str]:
    if not is_database_ready():
        raise HTTPException(status_code=503, detail="Database is not available")
    return {"status": "ok"}


@app.get("/version")
def get_version() -> dict[str, str]:
    # The Docker build sets COMMIT_SHA. On your own computer it is not set.
    return {"commit": os.getenv("COMMIT_SHA", "unknown")}
