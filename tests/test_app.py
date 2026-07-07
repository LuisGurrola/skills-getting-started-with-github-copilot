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


def test_unregister_participant_from_activity(client):
    response = client.delete("/activities/Chess Club/signup?email=alice@example.com")

    assert response.status_code == 200
    assert response.json()["message"] == "Removed alice@example.com from Chess Club"
    assert "alice@example.com" not in app_module.activities["Chess Club"]["participants"]


def test_unregister_missing_participant_returns_not_found(client):
    response = client.delete("/activities/Chess Club/signup?email=missing@example.com")

    assert response.status_code == 404
