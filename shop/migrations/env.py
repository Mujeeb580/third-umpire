"""Alembic runs this file to connect to the database and apply migrations."""

from alembic import context
from sqlalchemy import create_engine, pool

from app.database import get_database_url

engine = create_engine(
    get_database_url(), poolclass=pool.NullPool, connect_args={"connect_timeout": 10}
)

with engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
