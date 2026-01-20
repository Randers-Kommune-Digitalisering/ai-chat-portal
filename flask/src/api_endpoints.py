from flask import session
import logging
from utils.db_controller import get_db_client, get_user_conversations

from flask import Blueprint, jsonify


logger = logging.getLogger(__name__)
api_endpoints = Blueprint('api', __name__, url_prefix='/api')
db_client = get_db_client()


@api_endpoints.route('/status', methods=['GET'])
def status():
    return jsonify({"success": True, "message": "API is up and running"})


@api_endpoints.route('/conversations', methods=['GET'])
def get_conversations():
    user_info = session.get('user', {})
    logger.info(f"User info from session: {user_info}")
    session_db = None
    try:
        session_db = db_client.get_session()
        conversations = get_user_conversations(session_db, user_info.get('email'))
        return jsonify({
            "success": True,
            "conversations": [conv.to_dict(include_messages=False) for conv in conversations]
        })
    except Exception as e:
        logger.error(f"Error retrieving conversations: {e}")
        return jsonify({"success": False, "message": "Failed to retrieve conversations"}), 500
    finally:
        try:
            if session_db is not None:
                session_db.close()
        except Exception:
            pass
