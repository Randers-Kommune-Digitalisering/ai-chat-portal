import os
from dotenv import load_dotenv

# loads .env file, will not overide already set enviroment variables (will do nothing when testing, building and deploying)
load_dotenv()


def _getenv_str(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip()


DEBUG = os.getenv('DEBUG', 'False') in ['True', 'true']
PORT = os.getenv('PORT', '8080')
POD_NAME = os.getenv('POD_NAME', 'pod_name_not_set')

DISABLE_KEYCLOAK = os.getenv('DISABLE_KEYCLOAK', 'True').lower() in ('true', '1', 't')

KEYCLOAK_REALM = _getenv_str("KEYCLOAK_REALM")
KEYCLOAK_URL = _getenv_str("KEYCLOAK_URL")
KEYCLOAK_CLIENT_ID = _getenv_str("KEYCLOAK_CLIENT_ID")
KEYCLOAK_CLIENT_SECRET = _getenv_str("KEYCLOAK_CLIENT_SECRET")
COOKIE_SECRET = _getenv_str("COOKIE_SECRET")
# Flask uses SECRET_KEY for signed cookies/sessions.
# Keep COOKIE_SECRET for backwards compatibility, but also accept standard env names.
SECRET_KEY = COOKIE_SECRET or _getenv_str("SECRET_KEY") or _getenv_str("FLASK_SECRET_KEY")

POSTGRES_USER = os.environ.get('POSTGRES_USER', 'postgres').strip()
POSTGRES_PASS = os.environ.get('POSTGRES_PASS', 'mysecretpassword').strip()
POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'localhost').strip()
POSTGRES_PORT = os.environ.get('POSTGRES_PORT', '5432').strip()
POSTGRES_DB = os.environ.get('POSTGRES_DB', 'ai_chat_db').strip()
