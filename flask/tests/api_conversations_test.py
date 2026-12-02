from datetime import datetime
from unittest.mock import MagicMock

import pytest

import api_endpoints
from main import create_app
from models import Conversation


@pytest.fixture()
def app():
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


def _login(client):
    with client.session_transaction() as sess:
        sess["user"] = {"email": "test@test.dk", "name": "Test Testsen", "roles": ["demo-role"]}


def test_rename_conversation_success(client, monkeypatch):
    _login(client)
    monkeypatch.setattr(api_endpoints.db_client, "get_session", lambda: MagicMock())
    calls = []
    monkeypatch.setattr(
        api_endpoints, "rename_user_conversation",
        lambda _s, email, cid, title: calls.append((email, cid, title)) or True,
    )

    res = client.patch("/api/conversations/1", json={"title": "  Ny titel  "})
    assert res.status_code == 200
    assert res.get_json()["title"] == "Ny titel"
    assert calls == [("test@test.dk", 1, "Ny titel")]


@pytest.mark.parametrize("body", [{}, {"title": "   "}, {"title": 123}, {"title": "x" * 201}])
def test_rename_conversation_invalid_title(client, monkeypatch, body):
    _login(client)
    monkeypatch.setattr(api_endpoints, "rename_user_conversation", lambda *_: pytest.fail("should not be called"))

    res = client.patch("/api/conversations/1", json=body)
    assert res.status_code == 400


def test_rename_conversation_not_found(client, monkeypatch):
    _login(client)
    monkeypatch.setattr(api_endpoints.db_client, "get_session", lambda: MagicMock())
    monkeypatch.setattr(api_endpoints, "rename_user_conversation", lambda *_: False)

    res = client.patch("/api/conversations/999", json={"title": "Ny titel"})
    assert res.status_code == 404
