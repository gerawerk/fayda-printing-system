"""Non-PII print-job history service with SQLAlchemy and in-memory fallback."""

from datetime import datetime, timezone

from sqlalchemy import desc, select
from sqlalchemy.orm import sessionmaker

from app.infrastructure.database import get_session_factory
from app.infrastructure.models import PrintJobRecord
from app.schemas.printing import PrintJobSummary


def _to_summary(row: PrintJobRecord) -> PrintJobSummary:
    return PrintJobSummary(
        id=row.id,
        job_type=row.job_type,  # type: ignore[arg-type]
        print_mode=row.print_mode,  # type: ignore[arg-type]
        card_count=row.card_count,
        status=row.status,  # type: ignore[arg-type]
        operator_id=row.operator_id,
        created_at=row.created_at,
    )


class InMemoryJobHistoryStore:
    """Fallback in-memory non-PII job history store for dev/testing without DB."""

    def __init__(self) -> None:
        self._records: list[PrintJobSummary] = []

    def record_job(
        self,
        *,
        job_type: str,
        print_mode: str,
        card_count: int,
        status: str,
        operator_id: str,
    ) -> PrintJobSummary:
        entry = PrintJobSummary(
            id=len(self._records) + 1,
            job_type=job_type,  # type: ignore[arg-type]
            print_mode=print_mode,  # type: ignore[arg-type]
            card_count=card_count,
            status=status,  # type: ignore[arg-type]
            operator_id=operator_id,
            created_at=datetime.now(timezone.utc),
        )
        self._records.append(entry)
        return entry

    def list_jobs(self, limit: int = 50) -> list[PrintJobSummary]:
        return list(reversed(self._records[-limit:]))


class SqlAlchemyJobHistoryStore:
    """PostgreSQL/SQLAlchemy non-PII print-job history store with safe fallback."""

    def __init__(
        self,
        session_factory: sessionmaker,
        fallback: InMemoryJobHistoryStore | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._fallback = fallback or InMemoryJobHistoryStore()

    def record_job(
        self,
        *,
        job_type: str,
        print_mode: str,
        card_count: int,
        status: str,
        operator_id: str,
    ) -> PrintJobSummary:
        try:
            with self._session_factory() as session:
                row = PrintJobRecord(
                    job_type=job_type,
                    print_mode=print_mode,
                    card_count=card_count,
                    status=status,
                    operator_id=operator_id,
                )
                session.add(row)
                session.commit()
                session.refresh(row)
                return _to_summary(row)
        except Exception:
            return self._fallback.record_job(
                job_type=job_type,
                print_mode=print_mode,
                card_count=card_count,
                status=status,
                operator_id=operator_id,
            )

    def list_jobs(self, limit: int = 50) -> list[PrintJobSummary]:
        try:
            with self._session_factory() as session:
                stmt = (
                    select(PrintJobRecord)
                    .order_by(desc(PrintJobRecord.id))
                    .limit(limit)
                )
                rows = session.scalars(stmt).all()
                return [_to_summary(row) for row in rows]
        except Exception:
            return self._fallback.list_jobs(limit=limit)


_fallback_store = InMemoryJobHistoryStore()


def get_job_history_store() -> SqlAlchemyJobHistoryStore:
    """Return the SQLAlchemy-backed print-job history store."""
    return SqlAlchemyJobHistoryStore(
        session_factory=get_session_factory(),
        fallback=_fallback_store,
    )
