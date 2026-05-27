import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ProxyRequest, ProxyResponse
from app.security import authenticate_api_key, get_api_key_from_header
from app.services.logger import log_request
from app.services.rate_limiter import check_rate_limit
from app.services.target_validation import validate_target_url

router = APIRouter(prefix="/gateway", tags=["Gateway"])


@router.post("/proxy", response_model=ProxyResponse)
async def proxy_request(
    payload: ProxyRequest,
    request: Request,
    db: Session = Depends(get_db),
    raw_api_key: str = Depends(get_api_key_from_header),
):
    api_key = authenticate_api_key(db, raw_api_key)
    check_rate_limit(db, api_key)

    validate_target_url(payload.target_url)

    method = payload.method.upper()
    if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        raise HTTPException(status_code=400, detail="Unsupported HTTP method")

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.request(method, payload.target_url, json=payload.json_body)
            try:
                data = response.json()
            except ValueError:
                data = response.text

        log_request(db, api_key.id, request, response.status_code)
        return ProxyResponse(
            requested_url=payload.target_url,
            upstream_status_code=response.status_code,
            data=data,
        )
    except httpx.RequestError as exc:
        log_request(db, api_key.id, request, 502)
        raise HTTPException(status_code=502, detail=f"Upstream request failed: {exc}")
