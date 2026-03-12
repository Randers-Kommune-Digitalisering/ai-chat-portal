from datetime import datetime
from unittest.mock import MagicMock
import os

import pytest

import api_endpoints
from main import create_app
from models import Conversation
from utils import conversation_permits


def _generate_test_private_key_pem() -> str:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return pem.decode("utf-8")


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


def test_load_permit_requires_auth(client):
    res = client.post('/api/conversations/1/load-permit')
    assert res.status_code == 401


def test_load_permit_happy_path(client, monkeypatch):
    monkeypatch.setattr(conversation_permits, "CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM", _generate_test_private_key_pem())

    with client.session_transaction() as sess:
        sess['user'] = {'email': 'alice@example.com', 'name': 'Alice', 'roles': []}

    monkeypatch.setattr(api_endpoints.db_client, 'get_session', lambda: MagicMock())

    convo = Conversation(
        id=123,
        is_active=True,
        title='Hello',
        gpt_id='randers-gpt',
        user_email='alice@example.com',
        created_at=datetime(2026, 1, 1, 12, 0, 0),
        updated_at=datetime(2026, 1, 1, 12, 1, 0),
        thread_id='t-123',
    )

    monkeypatch.setattr(api_endpoints, 'get_user_conversation_by_id', lambda _s, _e, _id: convo)

    res = client.post('/api/conversations/123/load-permit')
    assert res.status_code == 200
    payload = res.get_json()
    assert payload['success'] is True
    assert isinstance(payload.get('permit'), str)
    assert payload['permit'].count('.') == 2
    assert isinstance(payload.get('expiresAt'), str)


def test_load_permit_not_owned_returns_404(client, monkeypatch):
    monkeypatch.setattr(conversation_permits, "CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM", _generate_test_private_key_pem())

    with client.session_transaction() as sess:
        sess['user'] = {'email': 'alice@example.com', 'name': 'Alice', 'roles': []}

    monkeypatch.setattr(api_endpoints.db_client, 'get_session', lambda: MagicMock())
    monkeypatch.setattr(api_endpoints, 'get_user_conversation_by_id', lambda _s, _e, _id: None)

    res = client.post('/api/conversations/999/load-permit')
    assert res.status_code == 404
