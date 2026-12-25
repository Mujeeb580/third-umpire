import os
from collections.abc import Iterator

import pytest

from app.database import get_engine


@pytest.fixture(autouse=True)
def forget_old_engine() -> Iterator[None]:
    """Each test starts and ends without a saved database connection."""
    get_engine.cache_clear()
    yield
    get_engine.cache_clear()


@pytest.fixture
def test_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use the test database. Its own variable protects any real database."""
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not set")
    monkeypatch.setenv("DATABASE_URL", url)
