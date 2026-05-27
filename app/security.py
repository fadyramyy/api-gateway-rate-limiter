import hashlib
import secrets
from fastapi import Header, HTTPException, status
from sqlalchemy.orm import Session
from app.models import ApiKey


def generate_api_key() -> str:
    return "ak_" + secrets.token_urlsafe(32)


def hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def key_prefix(api_key: str) -> str:
    return api_key[:10]


def get_api_key_from_header(x_api_key: str | None = Header(default=None)) -> str:
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )
    return x_api_key


def authenticate_api_key(db: Session, raw_key: str) -> ApiKey:
    hashed = hash_api_key(raw_key)
    api_key = db.query(ApiKey).filter(ApiKey.key_hash == hashed).first()
    if not api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    if not api_key.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="API key is disabled")
    return api_key
