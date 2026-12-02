"""Unit tests for SandboxInstance.fork errors.

The fork endpoint answers a rejected fork with the queued-operation error body
(``code``/``message``/``status_code``), the same shape as creation. The fork
must raise a SandboxAPIError carrying that message, not a ``KeyError`` from
parsing the body as the generic ``Error`` model.
"""

import httpx
import pytest

from blaxel.core import SandboxAPIError, SandboxInstance, SyncSandboxInstance
from blaxel.core.client.client import Client
from blaxel.core.client.models import Metadata, Sandbox, SandboxSpec

NAME_TOO_LONG = (
    "metadata.name is too long (maximum 49 characters): "
    "a-fork-name-that-is-far-longer-than-forty-nine-characters"
)


def _mock_fork_api(monkeypatch, status: int, body: dict) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/v0/sandboxes/source/fork"
        return httpx.Response(status, json=body)

    mock_client = Client(
        base_url="https://api.test/v0",
        httpx_args={"transport": httpx.MockTransport(handler)},
    )
    monkeypatch.setattr("blaxel.core.sandbox.default.sandbox.client", mock_client)
    monkeypatch.setattr("blaxel.core.sandbox.sync.sandbox.client", mock_client)


def _source(cls):
    sandbox = Sandbox(metadata=Metadata(name="source"), spec=SandboxSpec())
    sandbox.status = "DEPLOYED"
    return cls(sandbox)


FAILURES = [
    (400, "FORK_FAILED", NAME_TOO_LONG),
    (404, "SANDBOX_NOT_FOUND", "Sandbox source not found"),
    (409, "SANDBOX_ALREADY_EXISTS", "Sandbox target already exists"),
    (500, "FORK_FAILED", "internal error"),
]


@pytest.mark.parametrize("status,code,message", FAILURES)
async def test_fork_error_raises_sandbox_api_error_with_message(monkeypatch, status, code, message):
    _mock_fork_api(monkeypatch, status, {"code": code, "message": message, "status_code": status})

    with pytest.raises(SandboxAPIError) as excinfo:
        await _source(SandboxInstance).fork("target")

    assert str(excinfo.value) == message
    assert excinfo.value.status_code == status
    assert excinfo.value.code == code


@pytest.mark.parametrize("status,code,message", FAILURES)
def test_sync_fork_error_raises_sandbox_api_error_with_message(monkeypatch, status, code, message):
    _mock_fork_api(monkeypatch, status, {"code": code, "message": message, "status_code": status})

    with pytest.raises(SandboxAPIError) as excinfo:
        _source(SyncSandboxInstance).fork("target")

    assert str(excinfo.value) == message
    assert excinfo.value.status_code == status
    assert excinfo.value.code == code


async def test_fork_error_without_status_code_uses_http_status(monkeypatch):
    _mock_fork_api(monkeypatch, 400, {"code": "VALIDATION_FAILED", "message": "bad fork"})

    with pytest.raises(SandboxAPIError) as excinfo:
        await _source(SandboxInstance).fork("target")

    assert excinfo.value.status_code == 400
    assert str(excinfo.value) == "bad fork"
