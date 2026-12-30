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


def test_monday_outage_reaches_failing_after_three_failures() -> None:
    state = SiteState(status=SiteStatus.UNKNOWN)
    results = [True, False, False, False]

    for minute, succeeded in enumerate(results):
        state = next_state(
            state, succeeded=succeeded, recorded_at=NOW + timedelta(minutes=minute)
        )

    assert state.status == SiteStatus.FAILING
    assert state.consecutive_fails == 3


def test_monday_failure_during_recovery_restarts_the_15_minutes() -> None:
    state = SiteState(status=SiteStatus.UNKNOWN)
    results = (
        [True]  # 09:00, Healthy
        + [False] * 3  # 09:01 to 09:03, FAILING
        + [True] * 14  # 09:04 to 09:17, RECOVERING
        + [False]  # 09:18, FAILING
        + [True] * 15  # 09:19 to 09:33, RECOVERING
    )

    for minute, succeeded in enumerate(results):
        state = next_state(
            state, succeeded=succeeded, recorded_at=NOW + timedelta(minutes=minute)
        )
    assert state.status == SiteStatus.RECOVERING
    assert state.recovery_started_at == NOW + timedelta(minutes=19)
    state = next_state(state, succeeded=True, recorded_at=NOW + timedelta(minutes=34))
    assert state.status == SiteStatus.HEALTHY


def test_site_stays_failing_for_the_whole_outage() -> None:
    state = SiteState(status=SiteStatus.HEALTHY)
    statuses = []

    for minute in range(10):
        state = next_state(
            state, succeeded=False, recorded_at=NOW + timedelta(minutes=minute)
        )
        statuses.append(state.status)

    assert statuses == [SiteStatus.DEGRADED] * 2 + [SiteStatus.FAILING] * 8
