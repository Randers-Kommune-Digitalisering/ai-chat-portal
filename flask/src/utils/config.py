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

# DB_USER = os.environ["DB_USER"].strip()
# DB_PASS = os.environ["DB_PASS"].strip()
# DB_HOST = os.environ["DB_HOST"].strip()
# DB_PORT = os.environ["DB_PORT"].strip()
# DB_DATABASE = os.environ["DB_DATABASE"].strip()
