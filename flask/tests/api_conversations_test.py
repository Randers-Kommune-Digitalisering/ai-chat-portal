from datetime import datetime
from unittest.mock import MagicMock
import os

import pytest

import api_endpoints
from main import create_app
from models import Conversation


@pytest.fixture()
def app():
    # Mirror the env setup used in flask/tests/conf_test.py, but keep this test standalone.
    os.environ.setdefault("DEBUG", "False")
    os.environ.setdefault("POD_NAME", "test-pod")
    os.environ.setdefault("DISABLE_KEYCLOAK", "True")
    os.environ.setdefault("SECRET_KEY", "test-secret-key")

    app = create_app()
    app.config.update({"TESTING": True})
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_get_conversations_serializes_model(client, monkeypatch):
    # Ensure a user exists in the session
    with client.session_transaction() as sess:
        sess["user"] = {"email": "test@test.dk", "name": "Test Testsen", "roles": ["demo-role"]}

    # Stub out the DB session + query function
    monkeypatch.setattr(api_endpoints.db_client, "get_session", lambda: MagicMock())

    convo = Conversation(
        id=1,
        is_active=True,
        title="Test",
        gpt_id="gpt-1",
        user_email="test@test.dk",
        created_at=datetime(2026, 1, 20, 12, 0, 0),
        updated_at=datetime(2026, 1, 20, 12, 5, 0),
        thread_id="thread-1",
    )

    monkeypatch.setattr(api_endpoints, "get_user_conversations", lambda _session, _email: [convo])

    res = client.get("/api/conversations")
    assert res.status_code == 200

    payload = res.get_json()
    assert payload["success"] is True
    assert isinstance(payload["conversations"], list)
    assert payload["conversations"][0]["id"] == 1
    assert payload["conversations"][0]["created_at"] == "2026-01-20T12:00:00"
