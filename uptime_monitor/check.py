import asyncio
import time
from dataclasses import dataclass
from enum import StrEnum

import httpx

CHECK_TIMEOUT_SECONDS = 10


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
    response_ms: int | None = None


async def check_url(client: httpx.AsyncClient, url: str) -> CheckResult:
    """Make one GET request to a site and report what happened."""
    try:
        start_time = time.perf_counter()
        async with asyncio.timeout(CHECK_TIMEOUT_SECONDS):
            response = await client.get(url, timeout=None)
        response_ms = int((time.perf_counter() - start_time) * 1000)
        if response.status_code >= 200 and response.status_code < 300:
            return CheckResult(
                succeeded=True,
                http_status=response.status_code,
                response_ms=response_ms,
            )
        else:
            return CheckResult(
                succeeded=False,
                failure_reason=FailureReason.HTTP_STATUS,
                http_status=response.status_code,
                response_ms=response_ms,
            )
    except httpx.TimeoutException:
        return CheckResult(
            succeeded=False, failure_reason=FailureReason.TIMEOUT, response_ms=None
        )
    except httpx.RequestError:
        return CheckResult(
            succeeded=False, failure_reason=FailureReason.CONNECTION, response_ms=None
        )
    except TimeoutError:
        return CheckResult(
            succeeded=False, failure_reason=FailureReason.TIMEOUT, response_ms=None
        )
