"""Non-PII print-job history service."""

from datetime import datetime, timezone

from app.schemas.printing import PrintJobSummary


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


_default_store = InMemoryJobHistoryStore()


def get_job_history_store() -> InMemoryJobHistoryStore:
    """Return the active print-job history store."""
    return _default_store
