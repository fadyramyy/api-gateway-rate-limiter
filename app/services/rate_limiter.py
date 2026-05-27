from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.config import RATE_LIMIT_WINDOW_SECONDS
from app.models import ApiKey, RequestLog


def check_rate_limit(db: Session, api_key: ApiKey) -> None:
    window_start = datetime.now(timezone.utc) - timedelta(seconds=RATE_LIMIT_WINDOW_SECONDS)

    request_count = (
        db.query(RequestLog)
        .filter(RequestLog.api_key_id == api_key.id)
        .filter(RequestLog.created_at >= window_start)
        .count()
    )

    if request_count >= api_key.rate_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Limit: {api_key.rate_limit} requests per {RATE_LIMIT_WINDOW_SECONDS} seconds.",
        )
