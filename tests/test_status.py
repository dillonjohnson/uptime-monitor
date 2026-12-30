from datetime import UTC, datetime, timedelta

from uptime_monitor.status import SiteState, SiteStatus, next_state

NOW = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def test_healthy_site_becomes_degraded_after_one_failure() -> None:
    state = SiteState(status=SiteStatus.HEALTHY)

    result = next_state(state, succeeded=False, recorded_at=NOW)

    assert result.status == SiteStatus.DEGRADED
    assert result.consecutive_fails == 1
    assert result.recovery_started_at is None


def test_degraded_site_becomes_healthy_after_a_success() -> None:
    state = SiteState(status=SiteStatus.DEGRADED, consecutive_fails=2)

    result = next_state(state, succeeded=True, recorded_at=NOW)

    assert result.status == SiteStatus.HEALTHY
    assert result.consecutive_fails == 0
    assert result.recovery_started_at is None


def test_degraded_site_becomes_failing_on_the_third_failure() -> None:
    state = SiteState(status=SiteStatus.DEGRADED, consecutive_fails=2)
    result = next_state(state, succeeded=False, recorded_at=NOW)
    assert result.status == SiteStatus.FAILING
    assert result.consecutive_fails == 3
    assert result.recovery_started_at is None


def test_failing_site_starts_recovering_after_a_success() -> None:
    state = SiteState(status=SiteStatus.FAILING, consecutive_fails=3)
    result = next_state(state, succeeded=True, recorded_at=NOW)
    assert result.status == SiteStatus.RECOVERING
    assert result.consecutive_fails == 0
    assert result.recovery_started_at == NOW


def test_recovering_site_stays_recovering_before_15_minutes() -> None:
    state = SiteState(
        status=SiteStatus.RECOVERING, recovery_started_at=NOW - timedelta(minutes=3)
    )
    result = next_state(state, succeeded=True, recorded_at=NOW)
    assert result.status == SiteStatus.RECOVERING
    assert result.consecutive_fails == 0
    assert result.recovery_started_at == state.recovery_started_at


def test_recovering_site_becomes_healthy_at_15_minutes() -> None:
    state = SiteState(
        status=SiteStatus.RECOVERING, recovery_started_at=NOW - timedelta(minutes=15)
    )
    result = next_state(state, succeeded=True, recorded_at=NOW)
    assert result.status == SiteStatus.HEALTHY
    assert result.consecutive_fails == 0
    assert result.recovery_started_at is None


def test_recovering_site_becomes_failing_after_one_failure() -> None:
    state = SiteState(
        status=SiteStatus.RECOVERING, recovery_started_at=NOW - timedelta(minutes=6)
    )
    result = next_state(state, succeeded=False, recorded_at=NOW)
    assert result.status == SiteStatus.FAILING
    assert result.consecutive_fails == 1
    assert result.recovery_started_at is None


def test_unknown_site_becomes_healthy_after_a_success() -> None:
    state = SiteState(status=SiteStatus.UNKNOWN)
    result = next_state(state, succeeded=True, recorded_at=NOW)
    assert result.status == SiteStatus.HEALTHY
    assert result.consecutive_fails == 0
    assert result.recovery_started_at is None


def test_unknown_site_becomes_degraded_after_a_failure() -> None:
    state = SiteState(status=SiteStatus.UNKNOWN)
    result = next_state(state, succeeded=False, recorded_at=NOW)
    assert result.status == SiteStatus.DEGRADED
    assert result.consecutive_fails == 1
    assert result.recovery_started_at is None
