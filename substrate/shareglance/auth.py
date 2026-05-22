from __future__ import annotations

import secrets
from typing import Dict, Optional

from fastapi import Header, HTTPException

from shareglance.models import User, user_store


_tokens: Dict[str, str] = {}


def issue_token(user_id: str) -> str:
    t = secrets.token_urlsafe(24)
    _tokens[t] = user_id
    return t


def _parse_bearer(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    parts = value.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    return parts[1]


def current_user(authorization: Optional[str] = Header(default=None)) -> User:
    token = _parse_bearer(authorization)
    if token is None:
        raise HTTPException(status_code=401, detail="missing or malformed Authorization header")
    user_id = _tokens.get(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="invalid token")
    user = user_store.by_id(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="user not found")
    return user
