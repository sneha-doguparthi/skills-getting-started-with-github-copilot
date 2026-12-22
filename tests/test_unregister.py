import pytest


def test_unregister_removes_participant_and_keeps_others(client, activity_data):
    # Arrange
    participants = activity_data["Test Activity"]["participants"]
    participants.append("student@example.com")

    # Act
    response = client.delete(
        "/activities/Test Activity/signup", params={"email": "student@example.com"}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@example.com from Test Activity"
    }
    assert participants == ["other@example.com"]


@pytest.mark.parametrize(
    ("activity", "email", "detail"),
    [
        ("Missing Activity", "student@example.com", "Activity not found"),
        ("Test Activity", "missing@example.com", "Student not signed up for this activity"),
    ],
)
def test_unregister_missing_activity_or_participant(client, activity_data, activity, email, detail):
    # Arrange
    original_participants = activity_data["Test Activity"]["participants"].copy()

    # Act
    response = client.delete(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": detail}
    assert activity_data["Test Activity"]["participants"] == original_participants
