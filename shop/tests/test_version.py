import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_version_returns_running_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMIT_SHA", "abc123")

    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"commit": "abc123"}


def test_version_is_unknown_without_commit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("COMMIT_SHA", raising=False)

    response = client.get("/version")

    assert response.json() == {"commit": "unknown"}
