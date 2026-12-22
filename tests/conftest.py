import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_data(monkeypatch):
    data = {
        "Test Activity": {
            "description": "Test activity",
            "schedule": "Monday",
            "max_participants": 3,
            "participants": ["student@example.com", "other@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", data)
    return data


@pytest.fixture
def client(activity_data):
    with TestClient(app_module.app) as test_client:
        yield test_client
