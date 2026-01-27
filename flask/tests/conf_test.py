import os
import pytest
from main import create_app


def pytest_configure():
    # Ensure deterministic env for tests before app modules are imported.
    os.environ.setdefault("DEBUG", "False")
    os.environ.setdefault("POD_NAME", "test-pod")
    os.environ.setdefault("DISABLE_KEYCLOAK", "True")
    os.environ.setdefault("COOKIE_SECRET", "test-secret-key")


@pytest.fixture()
def app():
    app = create_app()
    app.config.update({
        "TESTING": True
    })
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def test_healthz(client):
    response = client.get('/healthz')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'success'


# def test_metrics(client):
#     # POD_NAME env var set in pytest.ini (test-pod)
#     response = client.get('/metrics')
#     assert response.status_code == 200
#     assert 'is_ready gauge\nis_ready{error_type="None",job_name="test-pod"} 1.0' in response.text
