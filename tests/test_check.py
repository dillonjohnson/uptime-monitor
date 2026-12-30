import asyncio

import httpx
import pytest

from uptime_monitor.check import FailureReason, check_url

URL = "https://example.com/health"


async def test_check_succeeds_when_the_site_returns_200() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(200))
    client = httpx.AsyncClient(transport=transport)

    result = await check_url(client, URL)

    assert result.succeeded is True
    assert result.http_status == 200
    assert result.failure_reason is None
    assert result.response_ms is not None
    assert result.response_ms >= 0


async def test_check_succeeds_when_the_site_returns_204() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(204))
    client = httpx.AsyncClient(transport=transport)

    result = await check_url(client, URL)

    assert result.succeeded is True
    assert result.http_status == 204
    assert result.failure_reason is None
    assert result.response_ms is not None
    assert result.response_ms >= 0


async def test_check_fails_when_the_site_returns_302() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(302))
    client = httpx.AsyncClient(transport=transport)

    result = await check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status == 302
    assert result.failure_reason == FailureReason.HTTP_STATUS
    assert result.response_ms is not None
    assert result.response_ms >= 0


async def test_check_fails_when_the_site_returns_500() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(500))
    client = httpx.AsyncClient(transport=transport)

    result = await check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status == 500
    assert result.failure_reason == FailureReason.HTTP_STATUS
    assert result.response_ms is not None
    assert result.response_ms >= 0


async def test_check_fails_when_the_site_never_answers() -> None:
    def never_answer(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("no answer", request=request)

    client = httpx.AsyncClient(transport=httpx.MockTransport(never_answer))

    result = await check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status is None
    assert result.failure_reason == FailureReason.TIMEOUT
    assert result.response_ms is None


async def test_check_fails_when_the_site_hangs_up() -> None:
    def hangs_up(request: httpx.Request) -> httpx.Response:
        raise httpx.RemoteProtocolError("server hung up", request=request)

    client = httpx.AsyncClient(transport=httpx.MockTransport(hangs_up))

    result = await check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status is None
    assert result.failure_reason == FailureReason.CONNECTION
    assert result.response_ms is None


async def test_check_fails_when_the_response_takes_too_long(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("uptime_monitor.check.CHECK_TIMEOUT_SECONDS", 0.01)

    async def answer_slowly(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(1)
        return httpx.Response(200)

    client = httpx.AsyncClient(transport=httpx.MockTransport(answer_slowly))
    result = await check_url(client, URL)
    assert result.succeeded is False
    assert result.http_status is None
    assert result.failure_reason == FailureReason.TIMEOUT
    assert result.response_ms is None
