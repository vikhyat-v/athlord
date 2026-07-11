"""Unit test for the example use case, using an injected fake clock (no I/O)."""

from datetime import datetime, timezone

from service_template.application.get_status import GetStatusUseCase


class _FrozenClock:
    def now(self) -> datetime:
        return datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_get_status_reports_healthy() -> None:
    use_case = GetStatusUseCase("svc", "1.2.3", _FrozenClock())
    status = use_case.execute()
    assert status.is_healthy
    assert status.service == "svc"
    assert status.version == "1.2.3"
