from dataclasses import dataclass
from enum import StrEnum

import httpx


class FailureReason(StrEnum):
    TIMEOUT = "TIMEOUT"
    CONNECTION = "CONNECTION"
    HTTP_STATUS = "HTTP_STATUS"


@dataclass(frozen=True)
class CheckResult:
    """What one check observed about a site."""

    succeeded: bool
    http_status: int | None = None
    failure_reason: FailureReason | None = None


def check_url(client: httpx.Client, url: str) -> CheckResult:
    """Make one GET request to a site and report what happened."""
    try:
        response = client.get(url)
        if response.status_code >= 200 and response.status_code < 300:
            return CheckResult(succeeded=True, http_status=response.status_code)
        else:
            return CheckResult(
                succeeded=False,
                failure_reason=FailureReason.HTTP_STATUS,
                http_status=response.status_code,
            )
    except httpx.TimeoutException:
        return CheckResult(succeeded=False, failure_reason=FailureReason.TIMEOUT)
    except httpx.RequestError:
        return CheckResult(succeeded=False, failure_reason=FailureReason.CONNECTION)
