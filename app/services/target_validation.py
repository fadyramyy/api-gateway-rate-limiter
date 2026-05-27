import ipaddress
import socket
from urllib.parse import urlparse

from fastapi import HTTPException, status

_PRIVATE_HOSTS = {"localhost", "localhost.localdomain"}


def _is_private_or_loopback(hostname: str) -> bool:
    host = hostname.strip().lower().rstrip(".")
    if host in _PRIVATE_HOSTS:
        return True

    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved
    except ValueError:
        pass

    try:
        # Resolve every address the hostname can point to. If any are private,
        # reject the target to reduce SSRF risk.
        for result in socket.getaddrinfo(host, None):
            resolved_ip = ipaddress.ip_address(result[4][0])
            if (
                resolved_ip.is_private
                or resolved_ip.is_loopback
                or resolved_ip.is_link_local
                or resolved_ip.is_multicast
                or resolved_ip.is_reserved
            ):
                return True
    except socket.gaierror:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target host could not be resolved")

    return False


def validate_target_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only http and https target URLs are allowed")
    if not parsed.hostname:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Target URL must include a valid hostname")
    if _is_private_or_loopback(parsed.hostname):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Private, localhost, and internal target URLs are not allowed")
