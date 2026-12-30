import os
from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


class DatabaseNotConfigured(Exception):
    """DATABASE_URL is missing."""


def get_database_url() -> str:
    # Copying or piping the address can add a space or line break at the end.
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise DatabaseNotConfigured("Set DATABASE_URL first")
    # Hosts give a plain address. SQLAlchemy also wants the driver name in it.
    return url.replace("postgresql://", "postgresql+psycopg://", 1)


@lru_cache
def get_engine() -> Engine:
    return create_engine(
        get_database_url(),
        # The free database sleeps when idle, so test old connections before use.
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )


def is_database_ready() -> bool:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except (DatabaseNotConfigured, SQLAlchemyError):
        return False
    return True
