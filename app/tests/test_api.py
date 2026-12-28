import pytest
from fastapi.testclient import TestClient

from app.api.dependency import db_session
from main import app


@pytest.fixture
def client(session_factory):
    def memory_session():
        with session_factory() as session:
            yield session

    app.dependency_overrides[db_session] = memory_session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_order(client):
    response = client.get("/orders/1")
    assert response.status_code == 200
    assert response.json() == {"item": "Keyboard", "quantity": 10, "status": "new"}


def test_get_missing_order(client):
    assert client.get("/orders/99").status_code == 404


def test_get_wrong_id(client):
    assert client.get("/orders/abc").status_code == 422


def test_cancel_is_saved(client):
    assert client.post("/orders/1/cancel").status_code == 200
    assert client.get("/orders/1").json()["status"] == "cancelled"


def test_cancel_shipped(client):
    assert client.post("/orders/3/cancel").status_code == 409


def test_cancel_missing(client):
    assert client.post("/orders/99/cancel").status_code == 404
