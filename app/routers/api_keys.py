from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from app.config import ADMIN_TOKEN
from app.database import get_db
from app.models import ApiKey
from app.schemas import ApiKeyCreate, ApiKeyCreated, ApiKeyPublic
from app.security import generate_api_key, hash_api_key, key_prefix

router = APIRouter(prefix="/api-keys", tags=["API Keys"])


def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin token")


@router.post("", response_model=ApiKeyCreated, status_code=201)
def create_api_key(payload: ApiKeyCreate, db: Session = Depends(get_db), _: None = Depends(require_admin)):
    raw_key = generate_api_key()
    api_key = ApiKey(
        owner_name=payload.owner_name,
        key_hash=hash_api_key(raw_key),
        key_prefix=key_prefix(raw_key),
        rate_limit=payload.rate_limit,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)

    return ApiKeyCreated(
        id=api_key.id,
        owner_name=api_key.owner_name,
        api_key=raw_key,
        key_prefix=api_key.key_prefix,
        rate_limit=api_key.rate_limit,
        is_active=api_key.is_active,
        created_at=api_key.created_at,
    )


@router.get("", response_model=list[ApiKeyPublic])
def list_api_keys(db: Session = Depends(get_db), _: None = Depends(require_admin)):
    return db.query(ApiKey).order_by(ApiKey.created_at.desc()).all()


@router.patch("/{api_key_id}/disable", response_model=ApiKeyPublic)
def disable_api_key(api_key_id: int, db: Session = Depends(get_db), _: None = Depends(require_admin)):
    api_key = db.get(ApiKey, api_key_id)
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    api_key.is_active = False
    db.commit()
    db.refresh(api_key)
    return api_key


@router.patch("/{api_key_id}/enable", response_model=ApiKeyPublic)
def enable_api_key(api_key_id: int, db: Session = Depends(get_db), _: None = Depends(require_admin)):
    api_key = db.get(ApiKey, api_key_id)
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    api_key.is_active = True
    db.commit()
    db.refresh(api_key)
    return api_key
