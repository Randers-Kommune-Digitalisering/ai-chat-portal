from flask import session
import logging
from utils.db_controller import get_db_client, get_user_conversations, disable_user_conversation, get_user_conversation_by_id
from utils.conversation_permits import issue_conversation_load_permit, PermitConfigError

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
    user_email = (user_info or {}).get('email')
    if not user_email:
        return jsonify({"success": False, "message": "Not authenticated"}), 401
    try:
        logger.info("Fetching conversations for user_email=%s", user_email)

        with db_client.session_scope() as db_session:
            conversations = get_user_conversations(db_session, user_email)
            return jsonify({
                "success": True,
                "conversations": [conv.to_dict(include_messages=False) for conv in conversations]
            })
    except Exception as e:
        logger.error(f"Error retrieving conversations: {e}")
        return jsonify({"success": False, "message": "Failed to retrieve conversations"}), 500


@api_endpoints.route('/conversations/<int:conversation_id>', methods=['DELETE'])
def disable_conversation(conversation_id: int):
    user_info = session.get('user', {})
    user_email = (user_info or {}).get('email')
    if not user_email:
        return jsonify({"success": False, "message": "Not authenticated"}), 401
    try:
        logger.info("Disabling conversation_id=%s for user_email=%s", conversation_id, user_email)

        with db_client.session_scope() as db_session:
            success = disable_user_conversation(db_session, user_email, conversation_id)
            if success:
                return jsonify({"success": True, "message": "Conversation disabled successfully"})
            else:
                return jsonify({"success": False, "message": "Conversation not found"}), 404
    except Exception as e:
        logger.error(f"Error disabling conversation: {e}")
        return jsonify({"success": False, "message": "Failed to disable conversation"}), 500


@api_endpoints.route('/conversations/<int:conversation_id>/load-permit', methods=['POST'])
def get_conversation_load_permit(conversation_id: int):
    """Mint a short-lived signed permit authorizing the chat-app to load a conversation.

    Security model:
    - The browser/iframe must not be trusted with raw conversation ids.
    - This endpoint verifies the authenticated session user owns the conversation.
    - The returned permit can be validated by the chat-app backend.
    """
    user_info = session.get('user', {})
    user_email = (user_info or {}).get('email')
    if not user_email:
        # In Keycloak mode the caller will typically be redirected by main.py before reaching here.
        # In DISABLE_KEYCLOAK mode, return 401 so the UI can re-fetch userinfo.
        return jsonify({"success": False, "message": "Not authenticated"}), 401

    try:
        with db_client.session_scope() as db_session:
            convo = get_user_conversation_by_id(db_session, user_email, conversation_id)
            if not convo:
                # Avoid leaking existence of other users' ids.
                return jsonify({"success": False, "message": "Conversation not found"}), 404

            issued = issue_conversation_load_permit(
                conversation_id=convo.id,
                gpt_id=getattr(convo, 'gpt_id', None),
                user_email=user_email,
            )

            return jsonify({
                "success": True,
                "permit": issued.token,
                "expiresAt": issued.expires_at.isoformat(),
            })
    except PermitConfigError as e:
        logger.error(f"Permit config error: {e}")
        return jsonify({"success": False, "message": "Permit signing not configured"}), 500
    except Exception as e:
        logger.error(f"Error issuing conversation load permit: {e}")
        return jsonify({"success": False, "message": "Failed to issue permit"}), 500
