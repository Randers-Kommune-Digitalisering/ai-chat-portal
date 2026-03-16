import os
from dotenv import load_dotenv

# loads .env file, will not overide already set enviroment variables (will do nothing when testing, building and deploying)
load_dotenv()


DEBUG = os.getenv('DEBUG', 'False') in ['True', 'true']
PORT = os.getenv('PORT', '8080')
POD_NAME = os.getenv('POD_NAME', 'pod_name_not_set')

DISABLE_KEYCLOAK = os.getenv('DISABLE_KEYCLOAK', 'False').lower() in ('true', '1', 't')

KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "").strip()
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "").strip()
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "").strip()
KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET", "").strip()
COOKIE_SECRET = os.getenv("COOKIE_SECRET", "").strip()

# Conversation load permit (portal-issued JWT/JWS used by chat-app)
# These are used to mint short-lived tokens authorizing loading a specific conversation.
CONVERSATION_LOAD_PERMIT_ISSUER = os.getenv("CONVERSATION_LOAD_PERMIT_ISSUER", "").strip() or "gpt-dashboard-portal"
CONVERSATION_LOAD_PERMIT_AUDIENCE = os.getenv("CONVERSATION_LOAD_PERMIT_AUDIENCE", "").strip() or "chat-app"
CONVERSATION_LOAD_PERMIT_TTL_SECONDS = int(os.getenv("CONVERSATION_LOAD_PERMIT_TTL_SECONDS", "60"))
CONVERSATION_LOAD_PERMIT_KID = os.getenv("CONVERSATION_LOAD_PERMIT_KID", "v1").strip() or "v1"

# RS256 (PEM). Set PRIVATE key here and distribute PUBLIC key to the chat-app for verification.
CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM = os.getenv("CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM", "").strip()

POSTGRES_USER = os.environ.get('POSTGRES_USER', 'postgres').strip()
POSTGRES_PASS = os.environ.get('POSTGRES_PASSWORD', 'mysecretpassword').strip()
POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'localhost').strip()
POSTGRES_PORT = os.environ.get('POSTGRES_PORT', '5432').strip()
POSTGRES_DB = os.environ.get('POSTGRES_DB', 'ai_chat_db').strip()
