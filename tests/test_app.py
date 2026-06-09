from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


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


def test_duplicate_signup_is_rejected():
    reset_activities()

    first_response = client.post("/activities/Chess Club/signup?email=student@mergington.edu")
    assert first_response.status_code == 200

    second_response = client.post("/activities/Chess Club/signup?email=student@mergington.edu")

    assert second_response.status_code == 400
    assert second_response.json() == {"detail": "Student is already signed up for this activity"}

    assert activities["Chess Club"]["participants"].count("student@mergington.edu") == 1


def test_unregister_participant_removes_them_from_activity():
    reset_activities()

    response = client.delete("/activities/Chess Club/participants/michael@mergington.edu")

    assert response.status_code == 200
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]
    assert "daniel@mergington.edu" in activities["Chess Club"]["participants"]
