import hmac

from fastapi import HTTPException, Request, status

from src.config.settings import get_settings


def constant_time_equals(a: str, b: str) -> bool:
    """Timing-safe string comparison. Never use `==` on secrets/tokens."""
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def require_api_token(request: Request) -> None:
    """FastAPI dependency: validates the `Authorization: Bearer <token>` header.

    Internal tool with a small number of trusted users — a single shared token compared
    in constant time is sufficient for now. Swap for full JWT/Supabase auth (see
    docs/security.md) once this platform has more than a handful of internal users.
    """
    settings = get_settings()
    auth_header = request.headers.get("authorization", "")
    if not auth_header.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    token = auth_header.split(" ", 1)[1].strip()
    if not constant_time_equals(token, settings.api_auth_token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
