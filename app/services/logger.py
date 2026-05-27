from fastapi import Request
from sqlalchemy.orm import Session
from app.models import RequestLog


def log_request(db: Session, api_key_id: int, request: Request, status_code: int) -> None:
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    entry = RequestLog(
        api_key_id=api_key_id,
        path=str(request.url.path),
        method=request.method,
        status_code=status_code,
        client_ip=client_ip,
        user_agent=user_agent,
    )
    db.add(entry)
    db.commit()
