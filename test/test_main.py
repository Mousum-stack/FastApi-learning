import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Patient Management System API"
    }


def test_about(client):
    response = client.get("/about")

    assert response.status_code == 200
    assert response.json() == {
        "message": "A fully functional API to manage patient records"
    }