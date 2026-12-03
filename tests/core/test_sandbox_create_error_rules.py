import json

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
