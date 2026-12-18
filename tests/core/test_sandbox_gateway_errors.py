"""Sandbox calls raise GatewayError, carrying the gateway's code, when the gateway answers for a sandbox.

A local HTTP server plays the Blaxel gateway; the SDK reaches it through
``force_url`` exactly as it reaches a real sandbox.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from blaxel.core import GatewayError, ResponseError
from blaxel.core.client.models import Metadata, Sandbox, SandboxSpec
from blaxel.core.sandbox import SandboxInstance, SyncSandboxInstance

UNAVAILABLE_MESSAGE = "Resource sandbox/eval-42 is currently not available"


def gateway_answer(code, status, *, retryable, dispatch_state="not_dispatched"):
    body = {
        "error": {
            "code": code,
            "dispatch_state": dispatch_state,
            "retryable": retryable,
            "safe_to_retry_request": True,
            "action": "Retry in about 60 seconds.",
            "message": UNAVAILABLE_MESSAGE,
            "origin": "platform",
            "status": status,
        }
    }
    headers = {
        "X-Blaxel-Error-Code": code,
        "X-Blaxel-Dispatch-State": dispatch_state,
        "X-Blaxel-Source": "platform",
    }
    return status, headers, body


def process_body(status):
    body = dict.fromkeys(["command", "completedAt", "logs", "startedAt", "stderr", "stdout"], "")
    body.update(status=status, exitCode=0, name="job", pid="1", workingDir="/")
    return 200, {}, body


class FakeGateway:
    """Answers each request with the next queued (status, headers, body); repeats the last."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.paths: list[str] = []
        gateway = self

        class Handler(BaseHTTPRequestHandler):
            def _answer(self):
                length = int(self.headers.get("Content-Length") or 0)
                if length:
                    self.rfile.read(length)
                gateway.paths.append(self.path)
                answer = gateway.answers.pop(0) if len(gateway.answers) > 1 else gateway.answers[0]
                status, headers, body = answer
                payload = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                for name, value in headers.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = do_PUT = do_DELETE = _answer  # noqa: N815

            def log_message(self, *args):
                pass

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"

    def __enter__(self):
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self._server.shutdown()
        self._server.server_close()


def sandbox_at(cls, url):
    return cls(Sandbox(metadata=Metadata(name="eval-42"), spec=SandboxSpec()), force_url=url)


@pytest.mark.asyncio
async def test_exec_on_unavailable_sandbox_raises_gateway_error_with_code():
    with FakeGateway(gateway_answer("WORKLOAD_UNAVAILABLE", 404, retryable=True)) as gateway:
        sandbox = sandbox_at(SandboxInstance, gateway.url)
        with pytest.raises(ResponseError) as excinfo:
            await sandbox.process.exec({"command": "echo hi"})

    error = excinfo.value
    assert isinstance(error, GatewayError)
    assert str(error) == f"WORKLOAD_UNAVAILABLE (404): {UNAVAILABLE_MESSAGE}"
    assert error.code == "WORKLOAD_UNAVAILABLE"
    assert error.status == 404
    assert error.dispatch_state == "not_dispatched"
    assert error.retryable is True
    assert error.response.status_code == 404


@pytest.mark.asyncio
async def test_streamed_exec_on_deleted_sandbox_raises_terminal_gateway_error():
    answer = gateway_answer("WORKLOAD_DELETED", 410, retryable=False)
    with FakeGateway(answer) as gateway:
        sandbox = sandbox_at(SandboxInstance, gateway.url)
        with pytest.raises(GatewayError) as excinfo:
            await sandbox.process.exec(
                {"command": "echo hi", "wait_for_completion": True, "on_log": lambda _: None}
            )

    assert str(excinfo.value).startswith("WORKLOAD_DELETED (410): ")
    assert excinfo.value.retryable is False


def test_sync_filesystem_read_raises_gateway_error():
    with FakeGateway(gateway_answer("WORKLOAD_UNAVAILABLE", 404, retryable=True)) as gateway:
        sandbox = sandbox_at(SyncSandboxInstance, gateway.url)
        with pytest.raises(ResponseError) as excinfo:
            sandbox.fs.read("/etc/hostname")

    assert isinstance(excinfo.value, GatewayError)
    assert str(excinfo.value) == f"WORKLOAD_UNAVAILABLE (404): {UNAVAILABLE_MESSAGE}"


@pytest.mark.asyncio
async def test_unknown_gateway_code_is_not_retryable_even_if_marked_retryable():
    answer = gateway_answer("SOME_FUTURE_CODE", 503, retryable=True)
    with FakeGateway(answer) as gateway:
        sandbox = sandbox_at(SandboxInstance, gateway.url)
        with pytest.raises(GatewayError) as excinfo:
            await sandbox.fs.read("/etc/hostname")

    assert excinfo.value.code == "SOME_FUTURE_CODE"
    assert excinfo.value.retryable is False


@pytest.mark.asyncio
async def test_sandbox_own_404_stays_a_plain_response_error():
    with FakeGateway((404, {}, {"error": "file not found"})) as gateway:
        sandbox = sandbox_at(SandboxInstance, gateway.url)
        with pytest.raises(ResponseError) as excinfo:
            await sandbox.fs.read("/missing")

    assert not isinstance(excinfo.value, GatewayError)


@pytest.mark.parametrize("cls", [SandboxInstance, SyncSandboxInstance])
@pytest.mark.asyncio
async def test_wait_stops_at_once_when_the_gateway_says_not_to_retry(cls):
    # A 503 is normally polled again; a non-retryable gateway answer is not.
    answer = gateway_answer("WORKLOAD_DELETED", 503, retryable=False)
    with FakeGateway(answer) as gateway:
        sandbox = sandbox_at(cls, gateway.url)
        with pytest.raises(GatewayError) as excinfo:
            result = sandbox.process.wait("job", max_wait=5000, interval=10)
            if cls is SandboxInstance:
                await result

    assert excinfo.value.code == "WORKLOAD_DELETED"
    assert len(gateway.paths) == 1


@pytest.mark.parametrize("cls", [SandboxInstance, SyncSandboxInstance])
@pytest.mark.asyncio
async def test_wait_keeps_polling_through_a_retryable_gateway_answer(cls):
    answers = (
        gateway_answer("WORKLOAD_UNAVAILABLE", 503, retryable=True),
        process_body("completed"),
    )
    with FakeGateway(*answers) as gateway:
        sandbox = sandbox_at(cls, gateway.url)
        result = sandbox.process.wait("job", max_wait=5000, interval=10)
        if cls is SandboxInstance:
            result = await result

    assert result.status == "completed"
    assert len(gateway.paths) == 2


# Every code the gateway sends with retryable: true, with the status it uses.
RETRYABLE_GATEWAY_ANSWERS = [
    ("WORKLOAD_UNAVAILABLE", 404, "not_dispatched"),
    ("WORKLOAD_UNREACHABLE", 503, "not_dispatched"),
    ("ROUTING_UNAVAILABLE", 503, "not_dispatched"),
    ("UPSTREAM_CONNECT_FAILED", 502, "not_dispatched"),
    ("UPSTREAM_CONNECT_TIMEOUT", 502, "not_dispatched"),
    ("UPSTREAM_ERROR", 502, "dispatched_unknown"),
    ("UPSTREAM_TIMEOUT", 504, "dispatched_unknown"),
    ("GATEWAY_INTERNAL_ERROR", 500, "dispatched_unknown"),
]


@pytest.mark.parametrize("cls", [SandboxInstance, SyncSandboxInstance])
@pytest.mark.parametrize("code,status,dispatch_state", RETRYABLE_GATEWAY_ANSWERS)
@pytest.mark.asyncio
async def test_wait_polls_through_a_retryable_code_to_the_deletion(
    cls, code, status, dispatch_state
):
    # A delete cuts the in-flight poll (502 UPSTREAM_ERROR); the next poll sees the deletion.
    answers = (
        gateway_answer(code, status, retryable=True, dispatch_state=dispatch_state),
        gateway_answer("WORKLOAD_DELETED", 410, retryable=False),
    )
    with FakeGateway(*answers) as gateway:
        sandbox = sandbox_at(cls, gateway.url)
        with pytest.raises(GatewayError) as excinfo:
            result = sandbox.process.wait("job", max_wait=5000, interval=10)
            if cls is SandboxInstance:
                await result

    assert excinfo.value.code == "WORKLOAD_DELETED"
    assert len(gateway.paths) == 2
