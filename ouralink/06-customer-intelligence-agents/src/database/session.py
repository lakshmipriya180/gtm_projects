from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.config.settings import get_settings

_engine = None
_SessionLocal: sessionmaker | None = None


def get_engine():
    global _engine
    if _engine is None:
        # pool_recycle + connect_timeout matter for serverless Postgres (Neon): a connection
        # idle too long can be silently dropped by the proxy, and the next query on it hangs
        # forever rather than erroring without these — found live when a long-running sync
        # script (many minutes between some queries, busy doing LLM calls in between) hung
        # indefinitely on exactly this.
        _engine = create_engine(
            get_settings().database_url,
            pool_pre_ping=True,
            pool_recycle=300,
            connect_args={"connect_timeout": 10},
        )
    return _engine


def get_session_factory() -> sessionmaker:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: yields a session, always closed after the request."""
    session_factory = get_session_factory()
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
