"""External ID on create, get_by_external_id and the list filter, against a stubbed control plane."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from blaxel.core import SandboxInstance, SyncSandboxInstance
from blaxel.core.client.models import Metadata, Sandbox, SandboxSpec
from blaxel.core.client.models.error import Error
from blaxel.core.client.types import UNSET
from blaxel.core.sandbox.default.sandbox import SandboxAPIError

RESPONSE = Sandbox(
    metadata=Metadata(name="ext-user-42-0123456789", external_id="user-42"),
    spec=SandboxSpec(region="us-was-1"),
)

kinds = pytest.mark.parametrize("kind", ["async", "sync"])


def _module(kind: str) -> str:
    return "default" if kind == "async" else "sync"


def _mock(kind: str):
    return AsyncMock if kind == "async" else MagicMock


async def _call(kind: str, method: str, *args, **kwargs):
    instance = SandboxInstance if kind == "async" else SyncSandboxInstance
    result = getattr(instance, method)(*args, **kwargs)
    return await result if kind == "async" else result


async def _create_body(kind: str, method: str, config: dict) -> dict:
    with patch(
        f"blaxel.core.sandbox.{_module(kind)}.sandbox.create_sandbox",
        new_callable=_mock(kind),
        return_value=RESPONSE,
    ) as create:
        await _call(kind, method, config)
    body = create.call_args.kwargs["body"]
    return body if isinstance(body, dict) else body.to_dict()


@kinds
@pytest.mark.parametrize("key", ["externalId", "external_id"])
@pytest.mark.parametrize("method", ["create", "create_if_not_exists"])
async def test_external_id_alone_is_a_configuration(kind, key, method):
    body = await _create_body(kind, method, {key: "user-42"})
    assert body["metadata"]["externalId"] == "user-42"
    # No name: the control plane names the sandbox from the external ID.
    assert not body["metadata"].get("name")


def _not_found(code) -> Error:
    error = Error(error="Sandbox not found", code=code)
    error._response = httpx.Response(404)
    return error


@kinds
@pytest.mark.parametrize("code", [UNSET, "RESOURCE_NOT_FOUND"])
async def test_get_by_external_id_reports_404(kind, code):
    with patch(
        f"blaxel.core.sandbox.{_module(kind)}.sandbox.get_sandbox_by_external_id",
        new_callable=_mock(kind),
        return_value=_not_found(code),
    ):
        with pytest.raises(SandboxAPIError) as raised:
            await _call(kind, "get_by_external_id", "user-42")
    assert raised.value.status_code == 404


@kinds
@pytest.mark.parametrize("external_id", [None, "user-42"])
async def test_list_sends_external_id_only_when_set(kind, external_id):
    with patch(
        f"blaxel.core.sandbox.{_module(kind)}.sandbox.list_sandboxes",
        new_callable=_mock(kind),
        return_value=[],
    ) as list_sandboxes:
        await _call(kind, "list", external_id=external_id)
    kwargs = list_sandboxes.call_args.kwargs
    if external_id is None:
        assert "external_id" not in kwargs
    else:
        assert kwargs["external_id"] == "user-42"
