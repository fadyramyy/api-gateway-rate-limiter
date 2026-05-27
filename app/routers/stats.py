from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ApiKey, RequestLog
from app.routers.api_keys import require_admin
from app.schemas import RequestLogPublic, UsageSummary

router = APIRouter(prefix="/stats", tags=["Usage Stats"])


@router.get("/summary", response_model=list[UsageSummary])
def usage_summary(db: Session = Depends(get_db), _: None = Depends(require_admin)):
    keys = db.query(ApiKey).all()
    summaries: list[UsageSummary] = []

    for key in keys:
        total = db.query(RequestLog).filter(RequestLog.api_key_id == key.id).count()
        successful = (
            db.query(RequestLog)
            .filter(RequestLog.api_key_id == key.id)
            .filter(RequestLog.status_code >= 200)
            .filter(RequestLog.status_code < 400)
            .count()
        )
        failed = total - successful
        summaries.append(
            UsageSummary(
                api_key_id=key.id,
                owner_name=key.owner_name,
                key_prefix=key.key_prefix,
                total_requests=total,
                successful_requests=successful,
                failed_requests=failed,
                rate_limit=key.rate_limit,
                is_active=key.is_active,
            )
        )
    return summaries


@router.get("/logs", response_model=list[RequestLogPublic])
def request_logs(limit: int = 50, db: Session = Depends(get_db), _: None = Depends(require_admin)):
    return db.query(RequestLog).order_by(RequestLog.created_at.desc()).limit(limit).all()
