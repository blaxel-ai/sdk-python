"""The Baseten access token stored by `bl login` reaches the Blaxel API only
with the user's own login, and survives a refresh of the bl access token."""

import base64
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest
import yaml

from blaxel.core.authentication import auth
from blaxel.core.authentication.devicemode import DeviceMode


def _jwt(expires_in: int) -> str:
    claims = json.dumps({"exp": int(time.time()) + expires_in}).encode()
    return "e30." + base64.urlsafe_b64encode(claims).decode().rstrip("=") + ".sig"


@pytest.fixture
def api():
    """A local Blaxel API recording each request's Baseten header."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.path, self.headers.get("X-Baseten-Authorization")))
            self._answer({})

        def do_POST(self):
            seen.append((self.path, self.headers.get("X-Baseten-Authorization")))
            body = {"access_token": _jwt(3600), "refresh_token": "refresh-2", "expires_in": 3600}
            self._answer({**body, "token_type": "Bearer"})

        def _answer(self, body):
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/v0", seen
    server.shutdown()


@pytest.fixture
def login(monkeypatch, tmp_path):
    """Write a bl login to ~/.blaxel/config.yaml in a temporary home."""
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    for var in ("BL_API_KEY", "BL_WORKSPACE", "BL_CLIENT_CREDENTIALS", "BL_ENV"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.delenv("BL_BASETEN_ACCESS_TOKEN", raising=False)

    def write(credentials):
        (tmp_path / ".blaxel").mkdir(exist_ok=True)
        config = {
            "context": {"workspace": "main"},
            "workspaces": [{"name": "main", "credentials": credentials}],
        }
        (tmp_path / ".blaxel" / "config.yaml").write_text(yaml.safe_dump(config))

    return write


def _user_login(access_token: str) -> dict:
    return {
        "access_token": access_token,
        "refresh_token": "refresh",
        "device_code": "device",
        "baseten_access_token": "baseten-1",
    }


def test_user_login_sends_the_baseten_token_to_the_api_only(api, login):
    base_url, seen = api
    login(_user_login(_jwt(3600)))
    with httpx.Client(auth=auth("prod", base_url)) as client:
        client.get(f"{base_url}/workspaces/main")
        client.get(base_url.replace("127.0.0.1", "localhost") + "/sandbox-host")
    assert seen == [("/v0/workspaces/main", "Bearer baseten-1"), ("/v0/sandbox-host", None)]


def test_refresh_keeps_the_baseten_token(api, login):
    base_url, seen = api
    login(_user_login(_jwt(60)))
    a = auth("prod", base_url)
    assert isinstance(a, DeviceMode)
    with httpx.Client(auth=a) as client:
        client.get(f"{base_url}/workspaces/main")
    assert seen == [("/v0/oauth/token", None), ("/v0/workspaces/main", "Bearer baseten-1")]


def test_env_var_overrides_the_stored_baseten_token(api, login, monkeypatch):
    base_url, seen = api
    login(_user_login(_jwt(3600)))
    monkeypatch.setenv("BL_BASETEN_ACCESS_TOKEN", "baseten-env")
    with httpx.Client(auth=auth("prod", base_url)) as client:
        client.get(f"{base_url}/workspaces/main")
    assert seen == [("/v0/workspaces/main", "Bearer baseten-env")]


def test_api_key_never_sends_the_baseten_token(api, login, monkeypatch):
    base_url, seen = api
    login({"apiKey": "bl_key", "baseten_access_token": "baseten-1"})
    monkeypatch.setenv("BL_BASETEN_ACCESS_TOKEN", "baseten-env")
    with httpx.Client(auth=auth("prod", base_url)) as client:
        client.get(f"{base_url}/workspaces/main")
    assert seen == [("/v0/workspaces/main", None)]
