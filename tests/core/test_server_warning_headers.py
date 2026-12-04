"""Server notices sent as ``Warning: 299`` headers reach users (ENG-35116).

A real local HTTP server returns the headers; the SDK's real clients call it. Each
test uses its own warning texts because reporting is once per process.
"""

import asyncio
import json
import threading
import warnings
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

import blaxel  # noqa: F401  (registers the response hooks on the shared client)
from blaxel.core.authentication.clientcredentials import ClientCredentials
from blaxel.core.authentication.devicemode import DeviceMode
from blaxel.core.authentication.types import CredentialsType
from blaxel.core.client import client as shared_client
from blaxel.core.client.api.workspaces.list_workspaces import asyncio as list_workspaces_async
from blaxel.core.client.api.workspaces.list_workspaces import sync as list_workspaces
from blaxel.core.common.server_warnings import BlaxelServerWarning

EXPIRED_ACCESS_TOKEN = "eyJhbGciOiJub25lIn0.eyJleHAiOjEwMDB9.sig"  # exp = 1970
FRESH_ACCESS_TOKEN = "eyJhbGciOiJub25lIn0.eyJleHAiOjQxMDI0NDQ4MDB9.sig"  # exp = 2100


class WarningServer:
    """Answers every request with 200 and the configured ``Warning`` header lines."""

    def __init__(self, warning_lines):
        self.warning_lines = warning_lines
        server = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _reply(self):
                length = int(self.headers.get("Content-Length", 0))
                self.rfile.read(length)
                if self.path == "/oauth/token":
                    body = {
                        "access_token": FRESH_ACCESS_TOKEN,
                        "refresh_token": "rt-1",
                        "expires_in": 3600,
                        "token_type": "Bearer",
                    }
                else:
                    body = []
                data = json.dumps(body).encode()
                self.send_response(200)
                for line in server.warning_lines:
                    self.send_header("Warning", line)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = _reply
            do_POST = _reply

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()


class NoAuth(httpx.Auth):
    def auth_flow(self, request):
        yield request


@pytest.fixture
def server_with(request):
    servers = []

    def start(*warning_lines):
        s = WarningServer(list(warning_lines))
        servers.append(s)
        return s

    yield start
    for s in servers:
        s.close()


@pytest.fixture
def api_client_at():
    old_base_url, old_auth = shared_client._base_url, shared_client._auth

    def point(url):
        shared_client.with_base_url(url)
        shared_client.with_auth(NoAuth())
        return shared_client

    yield point
    shared_client.with_base_url(old_base_url)
    shared_client.with_auth(old_auth)


def _reported(caught):
    return [str(w.message) for w in caught if issubclass(w.category, BlaxelServerWarning)]


def test_sync_api_calls_report_each_warning_text_once(server_with, api_client_at):
    server = server_with('299 - "sync notice A"', '299 - "sync notice B"')
    client = api_client_at(server.url)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        list_workspaces(client=client)
        list_workspaces(client=client)

    assert _reported(caught) == ["sync notice A", "sync notice B"]


def test_async_api_calls_report_each_warning_text_once(server_with, api_client_at):
    server = server_with('299 - "async notice"')
    client = api_client_at(server.url)

    async def call_twice():
        await list_workspaces_async(client=client)
        await list_workspaces_async(client=client)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        asyncio.run(call_twice())

    assert _reported(caught) == ["async notice"]


def test_comma_joined_values_with_commas_in_text_are_split_correctly(server_with, api_client_at):
    server = server_with(
        '299 - "joined one, with comma", 299 blaxel "joined two" "Wed, 21 Oct 2015 07:28:00 GMT"'
    )
    client = api_client_at(server.url)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        list_workspaces(client=client)

    assert _reported(caught) == ["joined one, with comma", "joined two"]


def test_other_codes_and_malformed_values_are_ignored(server_with, api_client_at):
    server = server_with(
        '199 - "miscellaneous warning"',
        "299 - unquoted text",
        "garbage",
        '299 - "kept notice"',
        '299 - "non-ascii é notice"',
    )
    client = api_client_at(server.url)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        list_workspaces(client=client)

    assert _reported(caught) == ["kept notice"]


def test_device_mode_refresh_reports_warning_once(server_with):
    server = server_with('299 - "device refresh notice"')
    creds = CredentialsType(
        access_token=EXPIRED_ACCESS_TOKEN, refresh_token="rt-0", device_code="dev-code"
    )

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        DeviceMode(creds.model_copy(), "my-ws", server.url).get_headers()
        DeviceMode(creds.model_copy(), "my-ws", server.url).get_headers()

    assert _reported(caught) == ["device refresh notice"]


def test_client_credentials_token_request_reports_warning_once(server_with):
    server = server_with('299 - "client credentials notice"', '299 - "second cc notice"')

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for _ in range(2):
            ClientCredentials(
                CredentialsType(client_credentials="Y2xpZW50OnNlY3JldA=="), "my-ws", server.url
            ).get_headers()

    assert _reported(caught) == ["client credentials notice", "second cc notice"]


def test_users_can_silence_server_warnings_by_category(server_with, api_client_at):
    server = server_with('299 - "silenced notice"')
    client = api_client_at(server.url)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        warnings.simplefilter("ignore", BlaxelServerWarning)
        list_workspaces(client=client)

    assert _reported(caught) == []
