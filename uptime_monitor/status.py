from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class SiteStatus(StrEnum):
    UNKNOWN = "UNKNOWN"
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    FAILING = "FAILING"
    RECOVERING = "RECOVERING"


FAILURE_THRESHOLD = 3
RECOVERY_WINDOW = 15 * 60  # 15 minutes


@dataclass(frozen=True)
class SiteState:
    """What the monitor remembers about a site between checks."""

    status: SiteStatus
    consecutive_fails: int = 0
    recovery_started_at: datetime | None = None


def next_state(state: SiteState, succeeded: bool, recorded_at: datetime) -> SiteState:
    """Work out a site's state after one completed check."""
    # TODO 3: return a new SiteState. Add one rule per test, not all at once.
    if state.status == SiteStatus.UNKNOWN or state.status == SiteStatus.HEALTHY:
        if succeeded:
            return SiteState(
                status=SiteStatus.HEALTHY, consecutive_fails=0, recovery_started_at=None
            )
        else:
            return SiteState(
                status=SiteStatus.DEGRADED,
                consecutive_fails=1,
                recovery_started_at=None,
            )
    elif state.status == SiteStatus.DEGRADED:
        if succeeded:
            return SiteState(
                status=SiteStatus.HEALTHY, consecutive_fails=0, recovery_started_at=None
            )
        else:
            if state.consecutive_fails >= FAILURE_THRESHOLD - 1:
                return SiteState(
                    status=SiteStatus.FAILING,
                    consecutive_fails=state.consecutive_fails + 1,
                    recovery_started_at=None,
                )
            else:
                return SiteState(
                    status=SiteStatus.DEGRADED,
                    consecutive_fails=state.consecutive_fails + 1,
                    recovery_started_at=None,
                )
    elif state.status == SiteStatus.FAILING:
        if succeeded:
            return SiteState(
                status=SiteStatus.RECOVERING,
                consecutive_fails=0,
                recovery_started_at=recorded_at,
            )
        else:
            return SiteState(
                status=SiteStatus.FAILING,
                consecutive_fails=state.consecutive_fails + 1,
                recovery_started_at=None,
            )
    elif state.status == SiteStatus.RECOVERING:
        if succeeded:
            if (
                recorded_at - state.recovery_started_at
            ).total_seconds() >= RECOVERY_WINDOW:
                return SiteState(
                    status=SiteStatus.HEALTHY,
                    consecutive_fails=0,
                    recovery_started_at=None,
                )
            else:
                return SiteState(
                    status=SiteStatus.RECOVERING,
                    consecutive_fails=0,
                    recovery_started_at=state.recovery_started_at,
                )
        else:
            return SiteState(
                status=SiteStatus.FAILING, consecutive_fails=1, recovery_started_at=None
            )
    else:
        raise ValueError(f"Unknown state: {state.status}")
