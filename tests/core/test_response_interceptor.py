import json

import httpx
import pytest

from blaxel.core.client.response_interceptor import (
    DOCUMENTATION_URL,
    authentication_error_interceptor_async,
    authentication_error_interceptor_sync,
)

EDGE_BLOCKS = [
    (b"", {"X-Blaxel-Error-Code": "REQUEST_BLOCKED"}),
    (b"Request blocked.", {}),
    (b"<html><body>Request Blocked</body></html>", {}),
    (json.dumps({"code": "REQUEST_BLOCKED", "message": "Blocked"}).encode(), {}),
    (json.dumps({"error": {"code": "REQUEST_BLOCKED", "message": "Blocked"}}).encode(), {}),
    (json.dumps({"code": 403, "error_code": "REQUEST_BLOCKED", "error": "Blocked"}).encode(), {}),
]


def _response(content, headers=None):
    return httpx.Response(
        403,
        content=content,
        headers=headers or {},
        request=httpx.Request("POST", "https://api.test/v0/sandboxes"),
    )


@pytest.mark.parametrize("content, headers", EDGE_BLOCKS)
def test_edge_block_is_left_without_the_authentication_docs(content, headers):
    response = _response(content, headers)

    authentication_error_interceptor_sync(response)

    assert response.content == content


@pytest.mark.parametrize("content, headers", EDGE_BLOCKS)
async def test_edge_block_is_left_without_the_authentication_docs_async(content, headers):
    response = _response(content, headers)

    await authentication_error_interceptor_async(response)

    assert response.content == content


async def test_authentication_errors_still_get_the_docs():
    body = {"code": "AUTHENTICATION_FAILED", "message": "bad key"}
    sync_response = _response(json.dumps(body).encode())
    async_response = _response(json.dumps(body).encode())

    authentication_error_interceptor_sync(sync_response)
    await authentication_error_interceptor_async(async_response)

    for response in (sync_response, async_response):
        assert json.loads(response.content) == {**body, "documentation": DOCUMENTATION_URL}
