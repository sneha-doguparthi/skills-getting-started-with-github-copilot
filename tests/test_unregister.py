import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        test_activity = {
            "description": "Test",
            "schedule": "Monday",
            "max_participants": 3,
            "participants": ["student@example.com", "other@example.com", "student@example.com"],
        }
        self.activity_patch = patch.dict(activities, {"Test Activity": test_activity})
        self.activity_patch.start()
        self.addCleanup(self.activity_patch.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_participant_and_keeps_others(self):
        response = self.client.delete(
            "/activities/Test Activity/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Test Activity"]["participants"],
            ["other@example.com"],
        )

    def test_unregister_missing_activity_or_participant(self):
        for activity, email, detail in [
            ("Missing Activity", "student@example.com", "Activity not found"),
            ("Test Activity", "missing@example.com", "Student not signed up for this activity"),
        ]:
            with self.subTest(activity=activity):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], detail)
                self.assertEqual(
                    len(self.client.get("/activities").json()["Test Activity"]["participants"]),
                    3,
                )
