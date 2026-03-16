import time
from dataclasses import dataclass
from datetime import datetime, timezone

from authlib.jose import jwt, JsonWebKey

from utils.config import (
    CONVERSATION_LOAD_PERMIT_AUDIENCE,
    CONVERSATION_LOAD_PERMIT_ISSUER,
    CONVERSATION_LOAD_PERMIT_KID,
    CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM,
    CONVERSATION_LOAD_PERMIT_TTL_SECONDS,
)


@dataclass(frozen=True)
class IssuedPermit:
    token: str
    expires_at: datetime


class PermitConfigError(RuntimeError):
    pass


def _get_signing_key():
    if not CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM:
        raise PermitConfigError("CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM is required")
    return JsonWebKey.import_key(CONVERSATION_LOAD_PERMIT_RS_PRIVATE_KEY_PEM)


def issue_conversation_load_permit(*, conversation_id: int, gpt_id: str | None, user_email: str | None) -> IssuedPermit:
    if not isinstance(conversation_id, int):
        raise ValueError("conversation_id must be int")

    if not isinstance(user_email, str) or not user_email.strip():
        raise ValueError("user_email is required to issue a conversation load permit")

    now = int(time.time())
    ttl = max(1, int(CONVERSATION_LOAD_PERMIT_TTL_SECONDS))
    exp = now + ttl

    header = {
        "alg": "RS256",
        "typ": "JWT",
        "kid": CONVERSATION_LOAD_PERMIT_KID,
    }

    payload: dict = {
        "iss": CONVERSATION_LOAD_PERMIT_ISSUER,
        "aud": CONVERSATION_LOAD_PERMIT_AUDIENCE,
        "iat": now,
        "exp": exp,
        "jti": f"cperm-{conversation_id}-{now}",
        "sub": user_email.strip(),
        "user_email": user_email.strip(),
        "conversation_id": conversation_id,
    }

    if gpt_id:  # May be used later for chat-app assistant validation, not required for permit issuance
        payload["gpt_id"] = gpt_id

    token = jwt.encode(header, payload, _get_signing_key()).decode("utf-8")
    return IssuedPermit(token=token, expires_at=datetime.fromtimestamp(exp, tz=timezone.utc))
