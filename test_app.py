
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["message"] == "Welcome to CloudAPI!"


def test_api_status(client):
    response = client.get("/api/status")

    assert response.status_code == 200
    assert response.json["status"] == "success"


def test_api_info(client):
    response = client.get("/api/info")

    assert response.status_code == 200
    assert response.json["application"] == "CloudAPI"
