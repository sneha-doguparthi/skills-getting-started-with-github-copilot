import pytest


def test_root_redirects_to_frontend(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_list_activities(client, activity_data):
    # Arrange
    expected_activities = activity_data

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client, activity_data):
    # Arrange
    email = "new@example.com"

    # Act
    response = client.post("/activities/Test Activity/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Activity"}
    assert activity_data["Test Activity"]["participants"] == [
        "student@example.com", "other@example.com", email
    ]


def test_signup_rejects_duplicate(client, activity_data):
    # Arrange
    email = "student@example.com"
    original_participants = activity_data["Test Activity"]["participants"].copy()

    # Act
    response = client.post("/activities/Test Activity/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert activity_data["Test Activity"]["participants"] == original_participants


def test_signup_rejects_unknown_activity(client, activity_data):
    # Arrange
    original_participants = activity_data["Test Activity"]["participants"].copy()

    # Act
    response = client.post(
        "/activities/Missing Activity/signup", params={"email": "new@example.com"}
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Test Activity"]["participants"] == original_participants


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    # Arrange
    original_participants = activity_data["Test Activity"]["participants"].copy()

    # Act
    response = client.request(method, "/activities/Test Activity/signup")

    # Assert
    assert response.status_code == 422
    assert activity_data["Test Activity"]["participants"] == original_participants
