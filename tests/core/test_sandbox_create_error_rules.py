import json
from types import SimpleNamespace

import httpx
import pytest

from blaxel.core import SandboxAPIError, SandboxInstance, SyncSandboxInstance
from blaxel.core.client import errors as client_errors
from blaxel.core.client.client import Client
from blaxel.core.sandbox.default import sandbox as async_module
from blaxel.core.sandbox.sync import sandbox as sync_module

CONFIG = {"name": "agent-errors", "region": "us-pdx-1"}
QUOTAS = "https://docs.blaxel.ai/Security/Quotas"
AUTH_UNAVAILABLE = {
    "code": "AUTHENTICATION_UNAVAILABLE",
    "message": "Unable to verify credentials, please retry",
}


@pytest.fixture(autouse=True)
def no_backoff(monkeypatch):
    monkeypatch.setattr(async_module, "_create_auth_retry_delay", lambda _: 0)


@pytest.fixture
def sleeps(monkeypatch):
    recorded: list[float] = []

    async def fake_async_sleep(seconds):
        recorded.append(seconds)

    monkeypatch.setattr(async_module.asyncio, "sleep", fake_async_sleep)
    monkeypatch.setattr(sync_module.time, "sleep", recorded.append)
    return recorded


def _mock_create(monkeypatch, status, body, headers=None):
    calls = []
    content = body if isinstance(body, bytes) else json.dumps(body).encode()

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(status, content=content, headers=headers or {})

    mock_client = Client(
        base_url="https://api.test/v0",
        httpx_args={"transport": httpx.MockTransport(handler)},
    )
    monkeypatch.setattr(async_module, "client", mock_client)
    monkeypatch.setattr(sync_module, "client", mock_client)
    return calls


async def _create(sync, **kwargs):
    if sync:
        return SyncSandboxInstance.create(CONFIG, **kwargs)
    return await SandboxInstance.create(CONFIG, **kwargs)


ATTRIBUTE_KEYS = {
    "response": "r",
    "body": "b",
    "args": ["a"],
    "status": "s",
    "retryable": "yes",
    "retry_after_seconds": "soon",
    "request_id": {"id": 1},
    "content": "c",
    "with_traceback": 1,
    "__class__": "x",
    "error_code": None,
    "action": 5,
}


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize(
    "status, code, expected",
    [
        (400, "INVALID_INPUT", SandboxAPIError),
        (409, "SANDBOX_ALREADY_EXISTS", SandboxAPIError),
        (403, "AUTHENTICATION_FAILED", SandboxAPIError),
        (403, "REQUEST_BLOCKED", SandboxAPIError),
        (404, "WORKSPACE_NOT_FOUND", client_errors.UnexpectedStatus),
        (429, "WORKSPACE_RATE_LIMIT_EXCEEDED", client_errors.RateLimitError),
        (429, "QUOTA_EXCEEDED", client_errors.QuotaExceededError),
        (503, "AUTHENTICATION_UNAVAILABLE", client_errors.UnexpectedStatus),
    ],
)
async def test_body_keys_named_like_error_attributes_leave_the_error_intact(
    monkeypatch, sleeps, sync, status, code, expected
):
    body = {"code": code, "message": "m", "status_code": status, **ATTRIBUTE_KEYS}
    _mock_create(monkeypatch, status, body)

    with pytest.raises(expected) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert error.body == body
    assert error.status == status
    assert error.status_code == status
    assert error.code == code
    assert isinstance(error.response, httpx.Response)
    assert error.response.status_code == status
    assert error.args == (str(error),)
    assert error.message == str(error)
    assert str(error).startswith(f"m (HTTP {status} {code}")
    assert error.retryable in (True, False, None)
    assert error.request_id is None
    assert error.action is None
    assert callable(error.with_traceback)


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize("status", [400, 403, 409, 429, 503])
@pytest.mark.parametrize("code", [{"a": 1}, ["x"], 5, True, None])
async def test_body_with_a_code_that_is_not_text_still_raises_a_typed_error(
    monkeypatch, sleeps, sync, status, code
):
    body = {"code": code, "error_code": code, "message": "m"}
    _mock_create(monkeypatch, status, body)

    with pytest.raises(
        client_errors.UnexpectedStatus if status in (429, 503) else SandboxAPIError
    ) as excinfo:
        await _create(sync)

    assert str(excinfo.value) == f"m (HTTP {status})"
    assert excinfo.value.body == body
    assert excinfo.value.status_code == status


@pytest.mark.parametrize("sync", [False, True])
async def test_older_body_without_message_gives_its_error_text_and_status(monkeypatch, sync):
    _mock_create(monkeypatch, 404, {"code": 404, "error": "Workspace not found"})

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync)

    assert str(excinfo.value) == "Workspace not found (HTTP 404)"
    assert excinfo.value.message == "Workspace not found (HTTP 404)"
    assert excinfo.value.status_code == 404


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize("status", [400, 401, 403, 409, 500])
async def test_older_body_on_a_modeled_status_raises_a_typed_error_with_its_text(
    monkeypatch, sync, status
):
    _mock_create(monkeypatch, status, {"code": status, "error": "Workspace not found"})

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync)

    assert excinfo.value.status_code == status
    assert str(excinfo.value).startswith(f"Workspace not found (HTTP {status})")


@pytest.mark.parametrize(
    "body, expected",
    [
        ({"code": 404, "message": "top", "error": {"message": "nested"}}, "top (HTTP 404)"),
        ({"code": 404, "error": {"message": "nested"}}, "nested (HTTP 404)"),
        ({"code": 404, "message": "", "error": "legacy"}, "legacy (HTTP 404)"),
    ],
)
async def test_message_comes_from_message_then_the_error_envelope_then_the_error_text(
    monkeypatch, body, expected
):
    _mock_create(monkeypatch, 404, body)

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await SandboxInstance.create(CONFIG)

    assert str(excinfo.value) == expected


async def test_modeled_body_with_a_null_message_uses_its_error_text_not_a_repr(monkeypatch):
    _mock_create(
        monkeypatch,
        409,
        {"code": "SANDBOX_ALREADY_EXISTS", "message": None, "error": "Sandbox agent-errors exists"},
    )

    with pytest.raises(SandboxAPIError) as excinfo:
        await SandboxInstance.create(CONFIG)

    assert str(excinfo.value) == "Sandbox agent-errors exists (HTTP 409 SANDBOX_ALREADY_EXISTS)"


@pytest.mark.parametrize("sync", [False, True])
async def test_error_envelope_gives_the_message_and_the_code(monkeypatch, sync):
    _mock_create(
        monkeypatch, 409, {"error": {"code": "CONFLICT", "message": "Sandbox name is taken"}}
    )

    with pytest.raises(client_errors.ConflictError) as excinfo:
        await _create(sync)

    assert str(excinfo.value) == "Sandbox name is taken (HTTP 409 CONFLICT)"


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize(
    "headers, clause, wait",
    [
        ({"X-Should-Retry": "true", "Retry-After": "5"}, "retry after 5 s", 5),
        ({"X-Should-Retry": " TRUE "}, "retry with backoff", None),
    ],
)
async def test_quota_429_follows_a_server_that_says_to_retry(
    monkeypatch, sync, headers, clause, wait
):
    body = {"code": "QUOTA_EXCEEDED", "message": "Sandbox quota exceeded", "status_code": 429}
    _mock_create(monkeypatch, 429, body, headers)

    with pytest.raises(client_errors.QuotaExceededError) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert error.retryable is True
    assert error.retry_after_seconds == wait
    assert "not retryable" not in str(error)
    assert str(error) == f"Sandbox quota exceeded (HTTP 429 QUOTA_EXCEEDED: {clause}: {QUOTAS})"


@pytest.mark.parametrize("sync", [False, True])
async def test_cluster_rate_limit_reports_the_region_and_wait(monkeypatch, sync):
    body = {"code": 429, "error_code": "CLUSTER_RATE_LIMIT_EXCEEDED", "message": "Region busy"}
    _mock_create(monkeypatch, 429, body, {"Retry-After": "5"})
    with pytest.raises(client_errors.RateLimitError) as caught:
        await _create(sync)
    error = caught.value
    assert error.code == "CLUSTER_RATE_LIMIT_EXCEEDED"
    assert error.retryable is True
    assert error.retry_after_seconds == 5
    assert "region's creation rate limit" in str(error)
    assert "retry after 5 s" in str(error)


@pytest.mark.parametrize("sync", [False, True])
async def test_rate_limit_follows_a_body_that_says_not_to_retry(monkeypatch, sync):
    body = {
        "code": "WORKSPACE_RATE_LIMIT_EXCEEDED",
        "message": "Too many sandbox creations",
        "status_code": 429,
        "retryable": False,
    }
    _mock_create(monkeypatch, 429, body, {"Retry-After": "7"})

    with pytest.raises(client_errors.RateLimitError) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert error.retryable is False
    assert error.retry_after_seconds is None
    assert str(error) == (
        "Too many sandbox creations (HTTP 429 WORKSPACE_RATE_LIMIT_EXCEEDED: too many creations"
        " in flight in this workspace; the server says not to retry)"
    )


@pytest.mark.parametrize("sync", [False, True])
async def test_quota_400_follows_a_server_that_says_to_retry(monkeypatch, sync):
    body = {"code": "QUOTA_EXCEEDED", "message": "Volume too big", "status_code": 400}
    _mock_create(monkeypatch, 400, body, {"X-Should-Retry": "true", "Retry-After": "9"})

    with pytest.raises(SandboxAPIError) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert error.retryable is True
    assert error.retry_after_seconds == 9
    assert str(error) == f"Volume too big (HTTP 400 QUOTA_EXCEEDED: retry after 9 s: {QUOTAS})"


@pytest.mark.parametrize("sync", [False, True])
async def test_invalid_api_key_follows_a_server_that_says_to_retry(monkeypatch, sync):
    body = {
        "code": "AUTHENTICATION_FAILED",
        "message": "The API key is not valid",
        "status_code": 403,
    }
    _mock_create(monkeypatch, 403, body, {"X-Should-Retry": "true", "Retry-After": "4"})

    with pytest.raises(SandboxAPIError) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert error.retryable is True
    assert error.retry_after_seconds == 4
    assert str(error) == (
        "The API key is not valid (HTTP 403 AUTHENTICATION_FAILED: this API key is not valid;"
        " retry after 4 s). Check the API key the SDK sends (BL_API_KEY) for a typo or a"
        " missing part; if it was deleted, create a new one in the Blaxel Console."
    )


async def test_request_blocked_follows_a_server_that_says_to_retry(monkeypatch):
    body = {"code": "REQUEST_BLOCKED", "message": "Blocked", "status_code": 403}
    _mock_create(monkeypatch, 403, body, {"X-Should-Retry": "true"})

    with pytest.raises(SandboxAPIError) as excinfo:
        await SandboxInstance.create(CONFIG)

    assert excinfo.value.retryable is True
    assert str(excinfo.value).startswith(
        "Blocked (HTTP 403 REQUEST_BLOCKED: blocked at the edge before the API read the request"
    )


RETRY_CLAUSES = ("retry after", "retry with backoff", "retry in a few seconds")
NO_RETRY_CLAUSES = ("not retryable", "not retried", "says not to retry")
DEFAULTS = [
    (429, "QUOTA_EXCEEDED", False),
    (400, "QUOTA_EXCEEDED", False),
    (429, "WORKSPACE_RATE_LIMIT_EXCEEDED", True),
    (429, "CLUSTER_RATE_LIMIT_EXCEEDED", True),
    (429, "RATE_LIMIT_EXCEEDED", True),
    (503, "AUTHENTICATION_UNAVAILABLE", True),
    (403, "AUTHENTICATION_FAILED", False),
    (401, "AUTHENTICATION_FAILED", False),
]
SIGNALS = [
    ({}, {}, None),
    ({"X-Should-Retry": "true"}, {}, True),
    ({"X-Should-Retry": "false"}, {}, False),
    ({}, {"retryable": True}, True),
    ({}, {"retryable": False}, False),
    ({"X-Should-Retry": "false"}, {"retryable": True}, False),
]


@pytest.mark.parametrize("status, code, default", DEFAULTS)
@pytest.mark.parametrize("headers, extra, signal", SIGNALS)
@pytest.mark.parametrize("retry_after", [None, "3"])
async def test_retryable_and_the_message_never_disagree(
    monkeypatch, sleeps, status, code, default, headers, extra, signal, retry_after
):
    body = {"code": code, "message": "m", "status_code": status, **extra}
    if retry_after:
        headers = {**headers, "Retry-After": retry_after}
    _mock_create(monkeypatch, status, body, headers)

    with pytest.raises((SandboxAPIError, client_errors.UnexpectedStatus)) as excinfo:
        await SandboxInstance.create(CONFIG)

    error = excinfo.value
    expected = default if signal is None else signal
    message = str(error)
    assert error.retryable is expected
    if expected:
        assert any(clause in message for clause in RETRY_CLAUSES), message
        assert not any(clause in message for clause in NO_RETRY_CLAUSES), message
        assert error.retry_after_seconds == (int(retry_after) if retry_after else None)
    else:
        assert not any(clause in message for clause in RETRY_CLAUSES), message
        assert any(clause in message for clause in NO_RETRY_CLAUSES), message
        assert error.retry_after_seconds is None


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize(
    "body, headers",
    [
        (
            {
                "code": "FORBIDDEN",
                "message": "Request blocked",
                "status_code": 403,
                "error": {"error_code": "REQUEST_BLOCKED"},
            },
            {},
        ),
        (
            {
                "code": "FORBIDDEN",
                "message": "Request blocked",
                "status_code": 403,
                "error": {"code": "REQUEST_BLOCKED"},
            },
            {},
        ),
        (
            {"code": "FORBIDDEN", "message": "Request blocked", "status_code": 403},
            {"X-Blaxel-Error-Code": "REQUEST_BLOCKED"},
        ),
        ({"code": 403, "error_code": "REQUEST_BLOCKED", "error": "Request blocked"}, {}),
        (b"", {"X-Blaxel-Error-Code": "REQUEST_BLOCKED"}),
        (b"Request blocked.", {}),
    ],
)
async def test_request_blocked_is_read_from_error_code_the_envelope_and_the_header(
    monkeypatch, sync, body, headers
):
    calls = _mock_create(monkeypatch, 403, body, headers)

    with pytest.raises((SandboxAPIError, client_errors.UnexpectedStatus)) as excinfo:
        await _create(sync)

    error = excinfo.value
    assert len(calls) == 1
    assert error.code == "REQUEST_BLOCKED"
    assert error.retryable is False
    assert str(error).startswith(
        "Request blocked (HTTP 403 REQUEST_BLOCKED: blocked at the edge before the API read"
    )


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize(
    "content",
    [json.dumps({"documentation": "https://docs.blaxel.ai"}).encode(), b"", b"<html/>"],
)
async def test_403_without_an_api_error_body_is_not_a_quota(monkeypatch, sync, content):
    _mock_create(monkeypatch, 403, content)

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync)

    assert str(excinfo.value) == async_module.EDGE_BLOCKED_MESSAGE


@pytest.mark.parametrize("sync", [False, True])
async def test_retry_after_header_wins_over_the_body(monkeypatch, sync):
    body = {
        "code": "RATE_LIMIT_EXCEEDED",
        "message": "Slow down",
        "status_code": 429,
        "retry_after": 30,
    }
    _mock_create(monkeypatch, 429, body, {"Retry-After": "5"})

    with pytest.raises(client_errors.RateLimitError) as excinfo:
        await _create(sync)

    assert excinfo.value.retry_after_seconds == 5
    assert str(excinfo.value).endswith("; retry after 5 s)")


@pytest.mark.parametrize("sync", [False, True])
async def test_retry_after_between_create_attempts_is_capped(monkeypatch, sleeps, sync):
    calls = _mock_create(monkeypatch, 503, AUTH_UNAVAILABLE, {"Retry-After": "3600"})

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync)

    assert sleeps == [async_module.CREATE_RETRY_AFTER_MAX_SECONDS] * 2
    assert async_module.CREATE_RETRY_AFTER_MAX_SECONDS == 10
    assert len(calls) == 3
    assert excinfo.value.status_code == 503


@pytest.mark.parametrize("sync", [False, True])
async def test_create_retries_stay_inside_the_create_timeout(monkeypatch, sync):
    calls = _mock_create(monkeypatch, 503, AUTH_UNAVAILABLE, {"Retry-After": "3600"})
    clock = SimpleNamespace(now=1_000.0)
    slept: list[float] = []

    def fake_sleep(seconds):
        slept.append(seconds)
        clock.now += seconds

    async def fake_async_sleep(seconds):
        fake_sleep(seconds)

    fake_time = SimpleNamespace(monotonic=lambda: clock.now, sleep=fake_sleep)
    monkeypatch.setattr(async_module, "time", fake_time)
    monkeypatch.setattr(sync_module, "time", fake_time)
    monkeypatch.setattr(async_module.asyncio, "sleep", fake_async_sleep)

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync, timeout=3)

    assert sum(slept) <= 3
    assert slept == [3.0]
    assert len(calls) == 2
    assert excinfo.value.status_code == 503
    assert "AUTHENTICATION_UNAVAILABLE" in str(excinfo.value)


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize(
    "body",
    [
        {
            "error": {
                "code": "AUTHENTICATION_UNAVAILABLE",
                "message": "Unable to verify credentials, please retry",
            }
        },
        {
            "code": "UNAVAILABLE",
            "message": "Unable to verify credentials, please retry",
            "details": {"error_code": "AUTHENTICATION_UNAVAILABLE"},
        },
    ],
)
async def test_auth_unavailable_in_the_envelope_or_details_is_retried(
    monkeypatch, sleeps, sync, body
):
    calls = _mock_create(monkeypatch, 503, body)

    with pytest.raises(client_errors.UnexpectedStatus) as excinfo:
        await _create(sync)

    assert len(calls) == 3
    assert excinfo.value.retryable is True
    assert str(excinfo.value).startswith(
        "Unable to verify credentials, please retry (HTTP 503 AUTHENTICATION_UNAVAILABLE: "
    )


@pytest.mark.parametrize("sync", [False, True])
@pytest.mark.parametrize("message", [None, "You do not have access to this workspace"])
async def test_v1_unauthorized_with_a_registered_access_denied_code_is_not_retried(
    monkeypatch, sleeps, sync, message
):
    body = {"code": "UNAUTHORIZED", "details": {"error_code": "WORKSPACE_ACCESS_DENIED"}}
    if message:
        body["message"] = message
    calls = _mock_create(monkeypatch, 403, body)

    with pytest.raises((SandboxAPIError, client_errors.UnexpectedStatus)) as excinfo:
        await _create(sync)

    assert len(calls) == 1
    assert excinfo.value.code == "WORKSPACE_ACCESS_DENIED"
    assert "attempts" not in str(excinfo.value)
    assert "HTTP 403 WORKSPACE_ACCESS_DENIED" in str(excinfo.value)


@pytest.mark.parametrize("sync", [False, True])
async def test_envelope_only_rate_limit_names_its_code_and_follows_its_retryable(monkeypatch, sync):
    body = {
        "error": {
            "code": "WORKSPACE_RATE_LIMIT_EXCEEDED",
            "message": "Too many sandbox creations",
            "retryable": False,
        }
    }
    _mock_create(monkeypatch, 429, body)

    with pytest.raises(client_errors.RateLimitError) as excinfo:
        await _create(sync)

    assert excinfo.value.retryable is False
    assert str(excinfo.value) == (
        "Too many sandbox creations (HTTP 429 WORKSPACE_RATE_LIMIT_EXCEEDED: too many creations"
        " in flight in this workspace; the server says not to retry)"
    )
