"""Shared FastAPI dependencies: DB session, auth, rate limiting, composed into one
`authenticated` dependency that every router uses."""

from collections.abc import Generator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from src.api.rate_limit import enforce_rate_limit
from src.core.security import require_api_token
from src.database.session import get_db


def get_db_session() -> Generator[Session, None, None]:
    yield from get_db()


def authenticated(request: Request, db: Session = Depends(get_db_session)) -> None:
    require_api_token(request)
    enforce_rate_limit(request, db)
