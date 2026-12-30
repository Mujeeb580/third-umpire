import logging
import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app import products
from app.database import DatabaseNotConfigured, is_database_ready

logger = logging.getLogger(__name__)

app = FastAPI()
app.include_router(products.router)


@app.exception_handler(DatabaseNotConfigured)
@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeoutError)
def handle_database_down(request: Request, error: Exception) -> JSONResponse:
    # The caller gets a short answer. The details go to our logs only.
    logger.error("Database is not available", exc_info=error)
    return JSONResponse({"detail": "Database is not available"}, status_code=503)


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
