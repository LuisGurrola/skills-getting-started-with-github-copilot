import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client():
    app_module.activities.clear()
    app_module.activities.update(
        {
            "Chess Club": {
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["alice@example.com"],
            }
        }
    )

    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_signup_for_activity(client):
    response = client.post("/activities/Chess Club/signup?email=bob@example.com")

    assert response.status_code == 200
    assert response.json()["message"] == "Signed up bob@example.com for Chess Club"
    assert "bob@example.com" in app_module.activities["Chess Club"]["participants"]


def test_signup_duplicate_participant_returns_error(client):
    response = client.post("/activities/Chess Club/signup?email=alice@example.com")

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_unregister_participant_from_activity(client):
    response = client.delete("/activities/Chess Club/signup?email=alice@example.com")

    assert response.status_code == 200
    assert response.json()["message"] == "Removed alice@example.com from Chess Club"
    assert "alice@example.com" not in app_module.activities["Chess Club"]["participants"]


def test_unregister_missing_participant_returns_not_found(client):
    response = client.delete("/activities/Chess Club/signup?email=missing@example.com")

    assert response.status_code == 404
