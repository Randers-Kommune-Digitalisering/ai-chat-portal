import os
import sys

from utils.config import POSTGRES_USER, POSTGRES_PASS, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB
from utils.database import DatabaseClient
from models import Base, Conversation
import logging


logger = logging.getLogger(__name__)


def get_db_client():
    return DatabaseClient(
        db_type='postgresql',
        database=POSTGRES_DB,
        username=POSTGRES_USER,
        password=POSTGRES_PASS,
        host=POSTGRES_HOST,
        port=POSTGRES_PORT
    )


def init_db_on_startup() -> None:
    """
    Ensure the Postgres database + tables exist.

    - Creates the database if it doesn't exist yet.
    - Creates SQLAlchemy tables (idempotent) based on models.Base metadata.
    """
    if os.getenv("INIT_DB_ON_STARTUP", "true").lower() in ("false", "0", "no"):
        return

    # Tests in this repo don't spin up Postgres, and `main.py` is imported during collection.
    if os.getenv("PYTEST_CURRENT_TEST") or "pytest" in sys.modules:
        return

    db_client = get_db_client()
    db_client.ensure_database_exists()

    try:
        engine = db_client.get_engine()
        Base.metadata.create_all(engine)
        logger.info("Database initialization complete (database + tables ensured)")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def get_user_conversations(session, user_email) -> list[Conversation]:
    try:
        conversations = (
            session.query(Conversation)
            .filter(
                Conversation.user_email == user_email,
                Conversation.is_active
            )
            .order_by(Conversation.updated_at.desc())
            .all()
        )
        return conversations
    except Exception as e:
        logger.error(f"Error fetching conversations for user {user_email}: {e}")
        return []


def get_user_conversation_by_id(session, user_email: str, conversation_id: int) -> Conversation | None:
    try:
        if not user_email:
            return None
        conversation = (
            session.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_email == user_email,
                Conversation.is_active,
            )
            .first()
        )
        return conversation
    except Exception as e:
        logger.error(f"Error fetching conversation {conversation_id} for user {user_email}: {e}")
        return None


def rename_user_conversation(session, user_email, conversation_id, title: str) -> bool:
    try:
        conversation = get_user_conversation_by_id(session, user_email, conversation_id)
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for rename")
            return False
        conversation.title = title
        session.commit()
        return True
    except Exception as e:
        logger.error(f"Error renaming conversation {conversation_id}: {e}")
        return False


def disable_user_conversation(session, user_email, conversation_id) -> bool:
    try:
        conversation = (
            session.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_email == user_email,
                Conversation.is_active
            )
            .first()
        )

        if conversation:
            conversation.is_active = False
            session.commit()
            return True
        else:
            logger.warning(f"Conversation {conversation_id} not found for user {user_email}")
            return False
    except Exception as e:
        logger.error(f"Error disabling conversation {conversation_id} for user {user_email}: {e}")
        return False
