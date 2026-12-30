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
        if response.status_code == 200:
            return CheckResult(succeeded=True, http_status=response.status_code)
        elif response.status_code >= 400:
            return CheckResult(
                succeeded=False,
                failure_reason=FailureReason.HTTP_STATUS,
                http_status=response.status_code,
            )
    except httpx.TimeoutException:
        return CheckResult(succeeded=False, failure_reason=FailureReason.TIMEOUT)
    except httpx.ConnectError:
        return CheckResult(succeeded=False, failure_reason=FailureReason.CONNECTION)
    # TODO 4 (after step 1 passes): handle a response that isn't 2xx.
    # TODO 5 (after step 2 passes): handle a site that never answers.
