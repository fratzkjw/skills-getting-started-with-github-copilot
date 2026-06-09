from fastapi.testclient import TestClient

import pytest

from src.app import activities, app


client = TestClient(app)


@pytest.fixture
def reset_activities():
    activities.clear()
    activities.update(
        {
            "Chess Club": {
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
            },
            "Programming Class": {
                "description": "Learn programming fundamentals and build software projects",
                "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
                "max_participants": 20,
                "participants": ["emma@mergington.edu", "sophia@mergington.edu"],
            },
        }
    )
    return activities


def test_get_activities_returns_available_activities(reset_activities):
    # Arrange
    reset_activities

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()["Chess Club"]["schedule"] == "Fridays, 3:30 PM - 5:00 PM"
    assert "Programming Class" in response.json()


def test_signup_adds_student_to_requested_activity(reset_activities):
    # Arrange
    reset_activities

    # Act
    response = client.post("/activities/Chess Club/signup?email=newstudent@mergington.edu")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Signed up newstudent@mergington.edu for Chess Club"}
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_returns_not_found_for_unknown_activity(reset_activities):
    # Arrange
    reset_activities

    # Act
    response = client.post("/activities/Unknown/signup?email=student@mergington.edu")

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_participant_removes_student_from_activity(reset_activities):
    # Arrange
    reset_activities

    # Act
    response = client.delete("/activities/Programming Class/participants/emma@mergington.edu")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Removed emma@mergington.edu from Programming Class"}
    assert "emma@mergington.edu" not in activities["Programming Class"]["participants"]
