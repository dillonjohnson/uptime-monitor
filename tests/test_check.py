import httpx

from uptime_monitor.check import FailureReason, check_url

URL = "https://example.com/health"


def test_check_succeeds_when_the_site_returns_200() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(200))
    client = httpx.Client(transport=transport)

    result = check_url(client, URL)

    assert result.succeeded is True
    assert result.http_status == 200
    assert result.failure_reason is None
    assert result.response_ms is not None
    assert result.response_ms >= 0


def test_check_succeeds_when_the_site_returns_204() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(204))
    client = httpx.Client(transport=transport)

    result = check_url(client, URL)

    assert result.succeeded is True
    assert result.http_status == 204
    assert result.failure_reason is None
    assert result.response_ms is not None
    assert result.response_ms >= 0


def test_check_fails_when_the_site_returns_302() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(302))
    client = httpx.Client(transport=transport)

    result = check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status == 302
    assert result.failure_reason == FailureReason.HTTP_STATUS
    assert result.response_ms is not None
    assert result.response_ms >= 0


def test_check_fails_when_the_site_returns_500() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(500))
    client = httpx.Client(transport=transport)

    result = check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status == 500
    assert result.failure_reason == FailureReason.HTTP_STATUS
    assert result.response_ms is not None
    assert result.response_ms >= 0


def test_check_fails_when_the_site_never_answers() -> None:
    def never_answer(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("no answer", request=request)

    client = httpx.Client(transport=httpx.MockTransport(never_answer))

    result = check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status is None
    assert result.failure_reason == FailureReason.TIMEOUT
    assert result.response_ms is None


def test_check_fails_when_the_site_hangs_up() -> None:
    def hangs_up(request: httpx.Request) -> httpx.Response:
        raise httpx.RemoteProtocolError("server hung up", request=request)

    client = httpx.Client(transport=httpx.MockTransport(hangs_up))

    result = check_url(client, URL)

    assert result.succeeded is False
    assert result.http_status is None
    assert result.failure_reason == FailureReason.CONNECTION
    assert result.response_ms is None
