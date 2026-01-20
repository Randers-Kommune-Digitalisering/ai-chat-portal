from flask import session
import logging

from flask import Blueprint, jsonify

logger = logging.getLogger(__name__)
api_endpoints = Blueprint('api', __name__, url_prefix='/api')


@api_endpoints.route('/status', methods=['GET'])
def status():
    return jsonify({"success": True, "message": "API is up and running"})


@api_endpoints.route('/conversations', methods=['GET'])
def get_conversations():
    user_info = session.get('user', {})
    logger.info(f"User info from session: {user_info}")
    try:
        # Placeholder for actual conversation retrieval logic
        conversations = [
            {"id": 1, "title": "Conversation 1", "gptId": "randers-gpt"},
            {"id": 2, "title": "Conversation 2", "gptId": "broen-gpt"},
            {"id": 3, "title": "Conversation 3 with a very long title to test UI capabilities", "gptId": "randers-gpt"},
        ]
        return jsonify({"success": True, "conversations": conversations})
    except Exception as e:
        logger.error(f"Error retrieving conversations: {e}")
        return jsonify({"success": False, "message": "Failed to retrieve conversations"}), 500
