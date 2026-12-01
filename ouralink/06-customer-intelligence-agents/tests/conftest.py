"""Shared pytest fixtures. `db_session` skips (rather than fails) when no Postgres is
reachable — this repo's DB-dependent tests are designed to run for real against
docker/docker-compose.yml locally and against the postgres service container in CI
(.github/workflows/ci.yml), not against a mocked DB.

Whatever Postgres DATABASE_URL points at may be a real dev/demo database, not a disposable
test DB — `db_session` therefore wraps every test in an outer transaction plus a SAVEPOINT and
rolls the whole thing back at teardown, so code under test (like
`src.ingestion.orchestrator.sync_source`, which calls `db.commit()` internally) can commit
freely without ever landing real rows. This is the standard SQLAlchemy "join a transaction"
test-isolation pattern. Do not weaken this to a plain `session.rollback()` — that does nothing
once the code under test has already committed, which is exactly the bug this fixture exists to
prevent (an earlier version of this fixture left a real `integration_test_source` row in the
live dev database)."""

import pytest
from sqlalchemy import event, text
from sqlalchemy.orm import Session, sessionmaker
from src.database.models import Base
from src.database.session import get_engine


@pytest.fixture(scope="session")
def _db_available() -> bool:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:  # noqa: BLE001
        return False


@pytest.fixture
def db_session(_db_available) -> Session:
    if not _db_available:
        pytest.skip("No reachable Postgres — run `make dev-up && make migrate` to enable DB tests.")

    Base.metadata.create_all(get_engine())

    connection = get_engine().connect()
    outer_transaction = connection.begin()
    session_factory = sessionmaker(bind=connection)
    session = session_factory()
    session.begin_nested()  # SAVEPOINT

    @event.listens_for(session, "after_transaction_end")
    def _restart_savepoint(sess, transaction):
        if transaction.nested and not transaction._parent.nested:
            sess.begin_nested()

    try:
        yield session
    finally:
        session.close()
        outer_transaction.rollback()  # discards everything, including nested commits
        connection.close()
