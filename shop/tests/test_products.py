import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import get_engine
from app.main import app

client = TestClient(app)


@pytest.mark.usefixtures("fresh_database")
def test_lists_the_sample_products() -> None:
    response = client.get("/products")

    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["limit"], body["offset"]) == (12, 20, 0)
    assert len(body["items"]) == 12
    first = body["items"][0]
    assert first == {
        "id": first["id"],
        "name": "English willow bat",
        "price_paisa": 4500000,
        "stock": 8,
    }


@pytest.mark.usefixtures("fresh_database")
def test_pages_show_every_product_once() -> None:
    # An updated row can move inside Postgres, so this also checks the ordering.
    with get_engine().begin() as connection:
        connection.execute(text("UPDATE products SET stock = 7 WHERE name = 'Helmet'"))

    ids: list[int] = []
    for offset in (0, 5, 10):
        body = client.get("/products", params={"limit": 5, "offset": offset}).json()
        assert body["total"] == 12
        ids += [item["id"] for item in body["items"]]

    assert len(ids) == 12
    assert ids == sorted(set(ids))


@pytest.mark.usefixtures("fresh_database")
def test_page_after_the_last_product_is_empty() -> None:
    body = client.get("/products", params={"offset": 100}).json()

    assert body["items"] == []
    assert body["total"] == 12


@pytest.mark.parametrize(
    "params", [{"limit": 0}, {"limit": 101}, {"offset": -1}, {"offset": 10_001}]
)
def test_rejects_impossible_pages(params: dict[str, int]) -> None:
    assert client.get("/products", params=params).status_code == 422


@pytest.mark.parametrize("url", [None, "postgresql://user:pass@127.0.0.1:1/db"])
def test_products_answer_503_without_a_database(
    monkeypatch: pytest.MonkeyPatch, url: str | None
) -> None:
    if url is None:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("DATABASE_URL", url)

    response = client.get("/products")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is not available"}
