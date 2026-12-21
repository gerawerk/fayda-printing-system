"""Tests for SQLAlchemy-backed non-PII print-job history persistence."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.infrastructure.models import Base
from app.services.job_history import SqlAlchemyJobHistoryStore


def test_sqlalchemy_job_history_store_persists_and_lists_jobs() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    store = SqlAlchemyJobHistoryStore(session_factory=session_factory)
    created = store.record_job(
        job_type="A4_SHEET",
        print_mode="SAMPLE",
        card_count=4,
        status="completed",
        operator_id="op-test",
    )

    assert created.id == 1
    assert created.card_count == 4
    assert created.operator_id == "op-test"

    jobs = store.list_jobs(limit=10)
    assert len(jobs) == 1
    assert jobs[0].job_type == "A4_SHEET"
    assert jobs[0].status == "completed"
    engine.dispose()
