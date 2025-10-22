import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
import bcrypt
import jwt
import uuid

from src.core.config import settings


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(subject: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=settings.ACCESS_TTL_MIN)
    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": uuid.uuid4().hex,
    }
    if extra_claims:
        payload.update(extra_claims)
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
    return token


def decode_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])


# Простая реализация блэклистов (только в рантайме)
_blacklisted_jtis: dict[str, int] = {}


def blacklist_token(jti: str, exp_ts: int) -> None:
    _blacklisted_jtis[jti] = exp_ts


def is_token_blacklisted(jti: str) -> bool:
    now_ts = int(time.time())
    # cleanup expired
    expired = [k for k, v in _blacklisted_jtis.items() if v < now_ts]
    for k in expired:
        _blacklisted_jtis.pop(k, None)
    exp = _blacklisted_jtis.get(jti)
    return exp is not None and exp >= now_ts


