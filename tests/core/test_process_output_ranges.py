"""Whole process output past 64 KB, output ranges and streamed file reads."""

import os
import stat

import httpx
import pytest

from blaxel.core.client.models import Metadata, Sandbox, SandboxSpec
from blaxel.core.common.settings import settings
from blaxel.core.sandbox.client.api.process import get_process_identifier_logs_raw
from blaxel.core.sandbox.client.client import Client
from blaxel.core.sandbox.client.models import ErrorResponse
from blaxel.core.sandbox.default.filesystem import SandboxFileSystem
from blaxel.core.sandbox.default.process import SandboxProcess
from blaxel.core.sandbox.output import TRUNCATION_MARKER, RangeTrim
from blaxel.core.sandbox.sync.filesystem import SyncSandboxFileSystem
from blaxel.core.sandbox.sync.process import SyncSandboxProcess
from blaxel.core.sandbox.types import SandboxConfiguration

CONFIG = SandboxConfiguration(
    Sandbox(metadata=Metadata(name="test"), spec=SandboxSpec()), force_url="http://localhost"
)


def process(status="completed", stdout="", stderr="", pid="42"):
    body = dict.fromkeys(["command", "completedAt", "startedAt"], "")
    body.update(
        status=status,
        exitCode=0,
        name="build",
        pid=pid,
        workingDir="/",
        stdout=stdout,
        stderr=stderr,
        logs=stdout + stderr,
    )
    return httpx.Response(200, json=body)


def raw(body: bytes, offset=0, size=None, retained=0, status="completed"):
    return httpx.Response(
        200,
        content=body,
        headers={
            "content-type": "application/octet-stream",
            "X-Log-Offset": str(offset),
            "X-Log-Size": str(len(body) if size is None else size),
            "X-Log-Retained-Offset": str(retained),
            "X-Log-Truncated": "false",
            "X-Process-Status": status,
        },
    )


def no_route():
    """The plain-text 404 gin sends for a route an older sandbox does not have."""
    return httpx.Response(404, text="404 page not found")


async def call(obj, method, *args, **kwargs):
    result = getattr(obj, method)(*args, **kwargs)
    return await result if hasattr(result, "__await__") else result


def make(cls, monkeypatch, route):
    requests = []

    def respond(request):
        requests.append(request)
        response = route(request)
        assert response is not None, f"unexpected {request.method} {request.url}"
        return response

    transport = httpx.MockTransport(respond)
    obj = cls(CONFIG)
    if cls in (SandboxProcess, SandboxFileSystem):
        client = httpx.AsyncClient(base_url="http://localhost", transport=transport)
        monkeypatch.setattr(obj, "get_client", lambda: client)
    else:
        monkeypatch.setattr(
            obj,
            "get_client",
            lambda: httpx.Client(base_url="http://localhost", transport=transport),
        )
    return obj, requests


PROCESSES = [SandboxProcess, SyncSandboxProcess]
FILESYSTEMS = [SandboxFileSystem, SyncSandboxFileSystem]


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_read_output_returns_bytes_and_their_place(cls, monkeypatch):
    p, requests = make(
        cls, monkeypatch, lambda r: raw(b"hello", offset=10, size=100, retained=4, status="running")
    )
    part = await call(p, "read_output", "build", stream="stderr", offset=10, limit=5)
    assert part.data == b"hello"
    assert (part.offset, part.size, part.retained_offset, part.truncated, part.status) == (
        10,
        100,
        4,
        False,
        "running",
    )
    assert requests[0].url.path == "/process/build/logs/raw"
    assert dict(requests[0].url.params) == {"stream": "stderr", "offset": "10", "limit": "5"}


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_read_output_on_an_older_sandbox(cls, monkeypatch):
    p, _ = make(cls, monkeypatch, lambda r: no_route())
    with pytest.raises(Exception, match="needs a newer sandbox API"):
        await call(p, "read_output", "build")


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_logs_returns_whole_streams(cls, monkeypatch):
    def route(request):
        if request.url.params["stream"] == "stdout":
            return raw(b"tail of stdout", offset=4096, size=5000, retained=4096)
        return raw(b"err")

    p, _ = make(cls, monkeypatch, route)
    assert await call(p, "logs", "build", "stdout") == TRUNCATION_MARKER + "tail of stdout"
    assert await call(p, "logs", "build", "stderr") == "err"
    assert await call(p, "logs", "build") == TRUNCATION_MARKER + "tail of stdouterr"


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_logs_falls_back_on_an_older_sandbox(cls, monkeypatch):
    def route(request):
        if request.url.path.endswith("/logs/raw"):
            return no_route()
        return httpx.Response(200, json={"stdout": "out", "stderr": "err", "logs": "outerr"})

    p, _ = make(cls, monkeypatch, route)
    assert await call(p, "logs", "build", "stdout") == "out"
    assert await call(p, "logs", "build") == "outerr"


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_wait_returns_the_whole_output(cls, monkeypatch):
    full = "x" * 200_000

    def route(request):
        if request.url.path == "/process/build/wait":
            return process(stdout=TRUNCATION_MARKER + "x" * 65536, stderr="warn")
        if request.url.path == "/process/42/logs/raw" and request.url.params["stream"] == "stdout":
            return raw(full.encode())
        return None

    p, _ = make(cls, monkeypatch, route)
    done = await call(p, "wait", "build")
    assert done.stdout == full
    assert done.stderr == "warn"
    assert done.logs == full + "warn"


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_wait_keeps_the_tail_on_an_older_sandbox(cls, monkeypatch):
    tail = TRUNCATION_MARKER + "last bytes"
    p, _ = make(
        cls,
        monkeypatch,
        lambda r: process(stdout=tail) if r.url.path.endswith("/wait") else no_route(),
    )
    assert (await call(p, "wait", "build")).stdout == tail


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_wait_reads_no_range_when_nothing_was_cut(cls, monkeypatch):
    p, requests = make(cls, monkeypatch, lambda r: process(stdout="short"))
    assert (await call(p, "wait", "build")).stdout == "short"
    assert len(requests) == 1


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_exec_wait_for_completion_returns_the_whole_output(cls, monkeypatch):
    def route(request):
        if request.url.path == "/process" and request.method == "POST":
            return process(stdout=TRUNCATION_MARKER + "tail", pid="7")
        if request.url.path == "/process/7/logs/raw":
            return raw(b"the whole output")
        return None

    p, _ = make(cls, monkeypatch, route)
    result = await call(p, "exec", {"command": "make", "wait_for_completion": True})
    assert result.stdout == "the whole output"


async def collect(fs, path, **kwargs):
    stream = fs.read_stream(path, **kwargs)
    if hasattr(stream, "__aiter__"):
        return b"".join([chunk async for chunk in stream])
    return b"".join(stream)


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_asks_for_the_range(cls, monkeypatch):
    content = b"0123456789"

    def route(request):
        assert request.headers["accept"] == "application/octet-stream"
        if request.headers.get("range") == "bytes=2-5":
            return httpx.Response(206, content=content[2:6])
        assert "range" not in request.headers
        return httpx.Response(200, content=content)

    fs, _ = make(cls, monkeypatch, route)
    assert await collect(fs, "/app/out.bin", offset=2, length=4) == b"2345"
    assert await collect(fs, "/app/out.bin") == content
    assert await collect(fs, "/app/out.bin", length=0) == b""


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_raises_on_a_missing_file(cls, monkeypatch):
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(404, json={"error": "not found"}))
    with pytest.raises(Exception):
        await collect(fs, "/app/missing")


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_download_streams_to_disk_and_leaves_nothing_on_failure(cls, monkeypatch, tmp_path):
    destination = tmp_path / "out.bin"
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(200, content=b"0123456789"))
    await call(fs, "download", "/app/out.bin", str(destination))
    assert destination.read_bytes() == b"0123456789"

    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(404, json={"error": "not found"}))
    with pytest.raises(Exception):
        await call(fs, "download", "/app/out.bin", str(destination))
    assert [p.name for p in tmp_path.iterdir()] == ["out.bin"]
    assert destination.read_bytes() == b"0123456789"


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_cuts_an_ignored_range_down_locally(cls, monkeypatch):
    # A server or proxy that ignores Range answers 200 with the whole file.
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(200, content=b"0123456789"))
    assert await collect(fs, "/app/out.bin", offset=2, length=4) == b"2345"
    assert await collect(fs, "/app/out.bin", offset=7) == b"789"


def test_range_trim_across_chunks():
    trim = RangeTrim(offset=3, length=5, status_code=200)
    pieces = [trim(chunk) for chunk in (b"01", b"2345", b"6789")]
    assert b"".join(pieces) == b"34567"
    assert trim.done
    assert RangeTrim(offset=3, length=5, status_code=206)(b"34567") == b"34567"


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_keeps_reserved_characters_in_the_name(cls, monkeypatch):
    def route(request):
        assert request.url.query == b""
        assert request.url.raw_path == b"/filesystem//tmp/report%23final%3F%25.txt"
        return httpx.Response(200, content=b"final")

    fs, _ = make(cls, monkeypatch, route)
    assert await collect(fs, "/tmp/report#final?%.txt") == b"final"


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_download_keeps_the_destination_on_a_redirect(cls, monkeypatch, tmp_path):
    destination = tmp_path / "report.txt"
    destination.write_bytes(b"previous")
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(307, headers={"location": "/x"}))
    with pytest.raises(Exception):
        await call(fs, "download", "/app/report.txt", str(destination))
    assert destination.read_bytes() == b"previous"
    assert [p.name for p in tmp_path.iterdir()] == ["report.txt"]


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_leaves_auth_headers_to_the_client(cls, monkeypatch):
    # With a forced URL the client sends no platform credentials: the read
    # must not add them back.
    monkeypatch.setattr(
        type(settings), "headers", property(lambda self: {"X-Blaxel-Authorization": "secret"})
    )

    def route(request):
        assert "x-blaxel-authorization" not in request.headers
        return httpx.Response(200, content=b"ok")

    fs, _ = make(cls, monkeypatch, route)
    assert await collect(fs, "/app/out.bin") == b"ok"


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_download_is_private_until_complete(cls, monkeypatch, tmp_path):
    destination = tmp_path / "secret.bin"
    modes = []

    def partial_mode():
        (partial,) = [p for p in tmp_path.iterdir() if p.name.endswith(".part")]
        modes.append(stat.S_IMODE(partial.stat().st_mode))

    if cls is SandboxFileSystem:

        async def read_stream(path, offset=None, length=None):
            partial_mode()
            yield b"data"
    else:

        def read_stream(path, offset=None, length=None):
            partial_mode()
            yield b"data"

    fs, _ = make(cls, monkeypatch, lambda r: None)
    monkeypatch.setattr(fs, "read_stream", read_stream)
    old_umask = os.umask(0o022)
    try:
        await call(fs, "download", "/app/secret.bin", str(destination), mode=0o640)
    finally:
        os.umask(old_umask)
    assert modes == [0o600]
    assert stat.S_IMODE(destination.stat().st_mode) == 0o640


@pytest.mark.parametrize("status", [400, 404, 416])
def test_generated_raw_logs_call_returns_api_errors(status):
    def respond(request):
        if request.url.params.get("offset") == "0":
            return httpx.Response(200, content=b"out")
        return httpx.Response(status, json={"error": "not here"})

    client = Client(
        base_url="http://localhost", httpx_args={"transport": httpx.MockTransport(respond)}
    )
    error = get_process_identifier_logs_raw.sync("42", client=client, offset=1)
    assert isinstance(error, ErrorResponse)
    assert error.error == "not here"
    output = get_process_identifier_logs_raw.sync("42", client=client, offset=0)
    assert output.payload.read() == b"out"


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_read_stream_rejects_a_directory(cls, monkeypatch):
    listing = {"name": "app", "path": "/app", "files": [], "subdirectories": []}
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(200, json=listing))
    with pytest.raises(IsADirectoryError):
        await collect(fs, "/app")

    # A JSON file is a download: it carries Content-Disposition.
    headers = {"content-type": "application/json", "content-disposition": "attachment"}
    fs, _ = make(cls, monkeypatch, lambda r: httpx.Response(200, content=b"{}", headers=headers))
    assert await collect(fs, "/app/a.json") == b"{}"


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_logs_falls_back_when_the_process_has_no_output_file(cls, monkeypatch):
    # The raw endpoint answers a JSON 404 for a process with no output file
    # (one restored from an older state); /logs still serves it from memory.
    def route(request):
        if request.url.path.endswith("/logs/raw"):
            return httpx.Response(404, json={"error": "process output file is unavailable"})
        return httpx.Response(200, json={"stdout": "out", "stderr": "err", "logs": "outerr"})

    p, _ = make(cls, monkeypatch, route)
    assert await call(p, "logs", "build", "stdout") == "out"
    assert await call(p, "logs", "build") == "outerr"


@pytest.mark.parametrize("cls", PROCESSES)
@pytest.mark.asyncio
async def test_logs_still_raises_for_an_unknown_process(cls, monkeypatch):
    p, _ = make(cls, monkeypatch, lambda r: httpx.Response(404, json={"error": "not found"}))
    with pytest.raises(Exception) as raised:
        await call(p, "logs", "missing")
    assert raised.value.response.status_code == 404


class ResetMidway(httpx.SyncByteStream, httpx.AsyncByteStream):
    """A body that sends its first bytes, then the connection is reset."""

    def __iter__(self):
        yield b"01234"
        raise httpx.ReadError("Connection reset by peer")

    async def __aiter__(self):
        yield b"01234"
        raise httpx.ReadError("Connection reset by peer")


@pytest.mark.parametrize("cls", FILESYSTEMS)
@pytest.mark.asyncio
async def test_download_restarts_after_a_connection_reset(cls, monkeypatch, tmp_path):
    monkeypatch.setattr("blaxel.core.sandbox.transient_retry.backoff_delay_seconds", lambda *a: 0)
    attempts = []

    def route(request):
        attempts.append(request)
        if len(attempts) == 1:
            return httpx.Response(200, stream=ResetMidway())
        return httpx.Response(200, content=b"0123456789")

    destination = tmp_path / "out.bin"
    fs, _ = make(cls, monkeypatch, route)
    await call(fs, "download", "/app/out.bin", str(destination))
    assert len(attempts) == 2
    assert destination.read_bytes() == b"0123456789"
    assert [p.name for p in tmp_path.iterdir()] == ["out.bin"]
