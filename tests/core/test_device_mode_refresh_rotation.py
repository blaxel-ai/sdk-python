"""Device-mode refresh against a local token server that rotates refresh tokens (ENG-35116).

Every test runs real clients (threads, processes, async) against a real HTTP server
and a real config file in a temporary HOME.
"""

import asyncio
import base64
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx
import pytest

from blaxel.core.authentication import CredentialsError, auth

EXPIRED_ACCESS_TOKEN = "eyJhbGciOiJub25lIn0.eyJleHAiOjEwMDB9.sig"  # exp = 1970

CONFIG = """\
context:
  workspace: my-ws
workspaces:
- name: other-ws
  credentials:
    apiKey: "other-key"
  env: "prod"
- name: my-ws
  credentials:
    access_token: eyJhbGciOiJub25lIn0.eyJleHAiOjEwMDB9.sig
    refresh_token: rt-0
    expires_in: 900
    device_code: dev-code-1
tracking: true
"""


def _jwt(exp: int, n: int) -> str:
    payload = base64.urlsafe_b64encode(json.dumps({"exp": exp, "n": n}).encode()).rstrip(b"=")
    return f"eyJhbGciOiJub25lIn0.{payload.decode()}.sig"


class TokenServer:
    """Minimal /oauth/token that rotates (or not) refresh tokens and records redemptions."""

    def __init__(self, rotate: bool = True, valid_refresh_tokens=("rt-0",)):
        self.rotate = rotate
        self.valid = set(valid_refresh_tokens)
        self.redeemed: list[str] = []
        self.issued_access: set[str] = set()
        self._count = 0
        self._lock = threading.Lock()
        server = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, status, body):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length))
                time.sleep(0.3)  # widen the window in which clients could race
                status, resp = server.redeem(body["refresh_token"])
                self._send(status, resp)

            def do_GET(self):
                token = self.headers.get("Authorization", "").removeprefix("Bearer ")
                ok = token in server.issued_access
                self._send(200 if ok else 401, {"ok": ok})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def redeem(self, refresh_token: str):
        with self._lock:
            self.redeemed.append(refresh_token)
            if refresh_token not in self.valid:
                return 400, {"error": "invalid_grant"}
            self._count += 1
            access = _jwt(int(time.time()) + 3600, self._count)
            self.issued_access.add(access)
            resp = {"access_token": access, "expires_in": 3600, "token_type": "Bearer"}
            if self.rotate:
                self.valid.discard(refresh_token)
                new = f"rt-{self._count}"
                self.valid.add(new)
                resp["refresh_token"] = new
            return 200, resp

    def close(self):
        self.httpd.shutdown()


@pytest.fixture
def home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".blaxel").mkdir(parents=True)
    (home / ".blaxel" / "config.yaml").write_text(CONFIG)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("BL_WORKSPACE", "my-ws")
    monkeypatch.setenv("BL_ENV", "prod")
    for name in ("BL_API_KEY", "BL_CLIENT_CREDENTIALS"):
        monkeypatch.delenv(name, raising=False)
    return home


@pytest.fixture
def server():
    s = TokenServer()
    yield s
    s.close()


def _stored(home: Path) -> str:
    return (home / ".blaxel" / "config.yaml").read_text()


def _stored_refresh_token(home: Path) -> str:
    for line in _stored(home).splitlines():
        if line.strip().startswith("refresh_token:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError("no refresh_token in config")


CHILD = """
import sys, time
from blaxel.core.authentication import auth
start_at, base_url = float(sys.argv[1]), sys.argv[2]
client = auth("prod", base_url)
time.sleep(max(0.0, start_at - time.time()))
print(client.get_headers()["Authorization"])
"""


def test_two_processes_refreshing_at_once_redeem_the_old_token_once(home, server):
    start_at = str(time.time() + 3)
    procs = [
        subprocess.Popen(
            [sys.executable, "-c", CHILD, start_at, server.url],
            env=dict(os.environ),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for _ in range(2)
    ]
    results = [p.communicate(timeout=30) for p in procs]

    assert [p.returncode for p in procs] == [0, 0], results
    headers = [out.strip() for out, _ in results]
    assert headers[0] == headers[1]
    assert server.redeemed == ["rt-0"]
    assert _stored_refresh_token(home) == "rt-1"


def test_two_threads_with_separate_clients_redeem_the_old_token_once(home, server):
    clients = [auth("prod", server.url), auth("prod", server.url)]
    errors: list[BaseException] = []

    def run(client):
        try:
            client.get_headers()
        except BaseException as e:
            errors.append(e)

    threads = [threading.Thread(target=run, args=(c,)) for c in clients]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert errors == []
    assert clients[0].credentials.refresh_token == "rt-1"
    assert clients[1].credentials.refresh_token == "rt-1"
    assert server.redeemed == ["rt-0"]
    assert _stored_refresh_token(home) == "rt-1"


def test_concurrent_async_requests_redeem_the_old_token_once(home, server):
    client_auth = auth("prod", server.url)

    async def main():
        async with httpx.AsyncClient(auth=client_auth) as client:
            return await asyncio.gather(*(client.get(f"{server.url}/protected") for _ in range(3)))

    responses = asyncio.run(main())

    assert [r.status_code for r in responses] == [200, 200, 200]
    assert server.redeemed == ["rt-0"]
    assert _stored_refresh_token(home) == "rt-1"


def test_rotated_token_is_saved_without_changing_the_rest_of_the_config(home, server):
    auth("prod", server.url).get_headers()

    lines = _stored(home).splitlines()
    assert [line for line in lines if not line.strip().startswith("access_token:")] == [
        "context:",
        "  workspace: my-ws",
        "workspaces:",
        "- name: other-ws",
        "  credentials:",
        '    apiKey: "other-key"',
        '  env: "prod"',
        "- name: my-ws",
        "  credentials:",
        "    refresh_token: rt-1",
        "    expires_in: 3600",
        "    device_code: dev-code-1",
        "tracking: true",
    ]
    assert lines[9] == f"    access_token: {sorted(server.issued_access)[0]}"
    assert oct((home / ".blaxel" / "config.yaml").stat().st_mode & 0o777) == "0o600"
    assert not (home / ".blaxel" / "config.yaml.lock").exists()


def test_second_refresh_redeems_the_rotated_token(home, server):
    client = auth("prod", server.url)
    client.get_headers()
    client.credentials = client.credentials.model_copy(
        update={"access_token": EXPIRED_ACCESS_TOKEN}
    )
    (home / ".blaxel" / "config.yaml").write_text(
        _stored(home).replace(sorted(server.issued_access)[0], EXPIRED_ACCESS_TOKEN)
    )

    client.get_headers()

    assert server.redeemed == ["rt-0", "rt-1"]
    assert _stored_refresh_token(home) == "rt-2"


def test_non_rotating_server_keeps_the_original_refresh_token(home):
    server = TokenServer(rotate=False)
    try:
        client = auth("prod", server.url)
        headers = client.get_headers()
    finally:
        server.close()

    assert headers["Authorization"].removeprefix("Bearer ") in server.issued_access
    assert client.credentials.refresh_token == "rt-0"
    assert _stored_refresh_token(home) == "rt-0"
    assert EXPIRED_ACCESS_TOKEN not in _stored(home)


def test_rejected_refresh_token_raises_not_authenticated_without_retrying(home):
    server = TokenServer(valid_refresh_tokens=())
    try:
        client = auth("prod", server.url)
        with pytest.raises(CredentialsError, match="bl login"):
            client.get_headers()
    finally:
        server.close()

    assert server.redeemed == ["rt-0"]
    assert _stored(home) == CONFIG


def test_rejected_refresh_token_fails_httpx_requests_instead_of_sending_them(home):
    server = TokenServer(valid_refresh_tokens=())
    try:
        with httpx.Client(auth=auth("prod", server.url)) as client:
            with pytest.raises(CredentialsError):
                client.get(f"{server.url}/protected")
    finally:
        server.close()


def test_tokens_saved_by_another_process_are_used_without_a_refresh(home, server):
    client = auth("prod", server.url)
    fresh = _jwt(int(time.time()) + 3600, 99)
    (home / ".blaxel" / "config.yaml").write_text(
        CONFIG.replace(EXPIRED_ACCESS_TOKEN, fresh).replace("rt-0", "rt-7")
    )

    headers = client.get_headers()

    assert headers["Authorization"] == f"Bearer {fresh}"
    assert client.credentials.refresh_token == "rt-7"
    assert server.redeemed == []


def test_stale_lock_left_by_a_crashed_process_is_broken(home, server):
    lock = home / ".blaxel" / "config.yaml.lock"
    lock.write_text("12345 1000\n")
    os.utime(lock, (time.time() - 60, time.time() - 60))

    started = time.monotonic()
    auth("prod", server.url).get_headers()

    assert time.monotonic() - started < 5
    assert server.redeemed == ["rt-0"]
    assert not lock.exists()


def test_failed_config_write_keeps_using_the_rotated_token_from_memory(home, server):
    config_dir = home / ".blaxel"
    client = auth("prod", server.url)
    config_dir.chmod(0o500)  # read-only: the rotated token cannot be saved
    try:
        client.get_headers()
        client.credentials = client.credentials.model_copy(
            update={"access_token": EXPIRED_ACCESS_TOKEN}
        )
        client.get_headers()
    finally:
        config_dir.chmod(0o700)

    assert server.redeemed == ["rt-0", "rt-1"]
    assert client.credentials.refresh_token == "rt-2"
    assert _stored(home) == CONFIG
