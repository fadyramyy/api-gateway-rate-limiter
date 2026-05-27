import pytest
from fastapi import HTTPException

from app.services.target_validation import validate_target_url


def test_rejects_localhost_proxy_targets():
    with pytest.raises(HTTPException) as exc:
        validate_target_url("http://localhost:8000/private")
    assert exc.value.status_code == 400


def test_allows_public_https_proxy_targets():
    validate_target_url("https://8.8.8.8/api")
