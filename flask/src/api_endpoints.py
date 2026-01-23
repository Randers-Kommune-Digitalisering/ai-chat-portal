from flask import session
import logging
from utils.db_controller import get_db_client, get_user_conversations, disable_user_conversation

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
    try:
        logger.info(f"User info from session: {user_info}")

        with db_client.session_scope() as db_session:
            conversations = get_user_conversations(db_session, user_info.get('email'))
            return jsonify({
                "success": True,
                "conversations": [conv.to_dict(include_messages=False) for conv in conversations]
            })
    except Exception as e:
        logger.error(f"Error retrieving conversations: {e}")
        return jsonify({"success": False, "message": "Failed to retrieve conversations"}), 500


@api_endpoints.route('/conversations/<conversation_id>', methods=['DELETE'])
def disable_conversation(conversation_id):
    user_info = session.get('user', {})
    try:
        logger.info(f"User info from session: {user_info}")

        with db_client.session_scope() as db_session:
            success = disable_user_conversation(db_session, user_info.get('email'), conversation_id)
            if success:
                return jsonify({"success": True, "message": "Conversation disabled successfully"})
            else:
                return jsonify({"success": False, "message": "Conversation not found"}), 404
    except Exception as e:
        logger.error(f"Error disabling conversation: {e}")
        return jsonify({"success": False, "message": "Failed to disable conversation"}), 500
