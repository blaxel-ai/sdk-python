"""Process exit webhook: exec sends the callback, the SDK verifies the event."""

import hashlib
import hmac
import json
import time
from typing import Any, cast

import httpx
import pytest

from blaxel.core import verify_process_exited_webhook, verify_webhook_signature
from blaxel.core.sandbox.client.models import ProcessExitedEvent, ProcessRequest
from blaxel.core.sandbox.client.models.process_exited_event_status import (
    ProcessExitedEventStatus,
)
from blaxel.core.sandbox.default.process import SandboxProcess
from blaxel.core.sandbox.sync.process import SyncSandboxProcess

SECRET = "a-random-secret-of-at-least-32-chars"
URL = "https://example.com/hooks/process"


def recording_transport() -> tuple[httpx.MockTransport, list[httpx.Request]]:
    seen: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            json={
                "pid": "42",
                "name": "build",
                "command": "npm run build",
                "status": "running",
                "exitCode": 0,
                "startedAt": "Wed, 01 Jan 2026 12:00:00 GMT",
                "completedAt": "",
                "logs": "",
                "stdout": "",
                "stderr": "",
                "workingDir": "/",
            },
        )

    return httpx.MockTransport(handle), seen


def sample(**overrides: Any) -> dict[str, Any]:
    event = {
        "type": "process.exited",
        "sandbox": "my-sandbox",
        "pid": "42",
        "name": "build",
        "command": "npm run build",
        "exitCode": 3,
        "status": "failed",
        "startedAt": "2026-01-01T12:00:00Z",
        "completedAt": "2026-01-01T12:00:05Z",
        "timestamp": int(time.time()),
    }
    event.update(overrides)
    return event


def sign(body: str, secret: str = SECRET) -> str:
    return "sha256=" + hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()


@pytest.mark.parametrize(
    "request_",
    [
        {"command": "npm run build", "callback_url": URL, "callback_secret": SECRET},
        {"command": "npm run build", "callbackUrl": URL, "callbackSecret": SECRET},
        ProcessRequest(command="npm run build", callback_url=URL, callback_secret=SECRET),
    ],
)
async def test_async_exec_sends_callback(request_: Any) -> None:
    transport, seen = recording_transport()
    process = cast(Any, object.__new__(SandboxProcess))
    process.get_client = lambda: httpx.AsyncClient(base_url="http://sandbox", transport=transport)
    await process.exec(request_)
    assert seen[0].url.path == "/process"
    body = json.loads(seen[0].content)
    assert body["callbackUrl"] == URL
    assert body["callbackSecret"] == SECRET


def test_sync_exec_sends_callback() -> None:
    transport, seen = recording_transport()
    process = cast(Any, object.__new__(SyncSandboxProcess))
    process.get_client = lambda: httpx.Client(base_url="http://sandbox", transport=transport)
    process.exec({"command": "npm run build", "callback_url": URL, "callback_secret": SECRET})
    body = json.loads(seen[0].content)
    assert body["callbackUrl"] == URL
    assert body["callbackSecret"] == SECRET


def test_signature_matches_sandbox_api_vector() -> None:
    # Same vector as TestSignCallbackMatchesAsyncSidecar in blaxel-ai/sandbox.
    assert verify_webhook_signature(
        '{"type":"process.exited","pid":"42"}',
        "sha256=1d52c33e98165a2a5722a19d23cf55df1beb338f3cdc3a191d9893fe9e9b591e",
        "test-secret",
    )


def test_verifies_and_types_a_signed_event() -> None:
    body = json.dumps(sample())
    event = verify_process_exited_webhook(body.encode(), sign(body), SECRET)
    assert isinstance(event, ProcessExitedEvent)
    assert event.exit_code == 3
    assert event.status == ProcessExitedEventStatus.FAILED
    assert event.name == "build"
    assert event.sandbox == "my-sandbox"


def test_keeps_go_nanosecond_timestamps() -> None:
    # sandbox-api sends Go RFC 3339 times with nanoseconds and a Z suffix,
    # which datetime.fromisoformat rejects on Python 3.10.
    body = json.dumps(
        sample(
            startedAt="2026-12-14T17:36:41.162982463Z",
            completedAt=None,
        )
    )
    event = verify_process_exited_webhook(body, sign(body), SECRET)
    assert event.started_at == "2026-12-14T17:36:41.162982463Z"
    assert event.completed_at is None


def test_rejects_tampered_body_wrong_secret_and_missing_signature() -> None:
    body = json.dumps(sample())
    signature = sign(body)
    with pytest.raises(ValueError, match="signature"):
        verify_process_exited_webhook(
            body.replace('"exitCode": 3', '"exitCode": 0'), signature, SECRET
        )
    with pytest.raises(ValueError, match="signature"):
        verify_process_exited_webhook(body, sign(body, "x" * 32), SECRET)
    with pytest.raises(ValueError, match="signature"):
        verify_process_exited_webhook(body, "", SECRET)


def test_rejects_replayed_event() -> None:
    body = json.dumps(sample(timestamp=int(time.time()) - 3600))
    with pytest.raises(ValueError, match="Expired"):
        verify_process_exited_webhook(body, sign(body), SECRET)


def test_rejects_other_event_type() -> None:
    body = json.dumps(sample(type="other"))
    with pytest.raises(ValueError, match="Not a process.exited"):
        verify_process_exited_webhook(body, sign(body), SECRET)
