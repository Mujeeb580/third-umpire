import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import get_database_url, get_engine
from app.main import app

client = TestClient(app)


def test_url_is_cleaned_and_gets_the_driver_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", " postgresql://user:pass@host/db\r\n")

    assert get_database_url() == "postgresql+psycopg://user:pass@host/db"


def test_not_ready_without_a_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert client.get("/health/ready").status_code == 503
    # The app itself is still alive.
    assert client.get("/health/live").status_code == 200


def test_not_ready_when_the_database_is_down(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@127.0.0.1:1/db")

    assert client.get("/health/ready").status_code == 503


@pytest.mark.usefixtures("test_database")
def test_ready_with_a_real_database() -> None:
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.usefixtures("test_database")
def test_migrations_go_down_and_up() -> None:
    config = Config("alembic.ini")
    command.upgrade(config, "head")

    command.downgrade(config, "base")
    assert not inspect(get_engine()).has_table("products")

    command.upgrade(config, "head")
    assert inspect(get_engine()).has_table("products")


@pytest.mark.usefixtures("test_database")
@pytest.mark.parametrize(("price", "stock"), [(0, 5), (100, -1)])
def test_database_rejects_impossible_products(price: int, stock: int) -> None:
    command.upgrade(Config("alembic.ini"), "head")
    insert = text(
        "INSERT INTO products (name, price_paisa, stock) VALUES ('Bat', :price, :stock)"
    )

    with get_engine().begin() as connection, pytest.raises(IntegrityError):
        connection.execute(insert, {"price": price, "stock": stock})
