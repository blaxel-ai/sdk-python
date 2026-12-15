"""Drive and upgrade wrappers keep their error types for newly declared statuses.

Before the sandbox spec declared unmount 404, mount 507 and upgrade 400, the
generated client raised a typed BlaxelError for them. Now it returns a modeled
ErrorResponse, and the wrappers must still raise that typed error; statuses
that were already modeled keep their plain message.
"""

from typing import Any

import httpx
import pytest

from blaxel.core.errors import BlaxelError
from blaxel.core.sandbox.client.api.drive import (
    delete_drives_mount_mount_path,
    post_drives_mount,
)
from blaxel.core.sandbox.client.api.system import post_upgrade
from blaxel.core.sandbox.client.client import Client
from blaxel.core.sandbox.client.models import ProcessRequest
from blaxel.core.sandbox.default import drive as async_drive
from blaxel.core.sandbox.default import system as async_system
from blaxel.core.sandbox.sync import drive as sync_drive
from blaxel.core.sandbox.sync import system as sync_system
from blaxel.core.sandbox.types import SandboxConfiguration

CONFIG = SandboxConfiguration(sandbox=None, force_url="http://sandbox")  # type: ignore[arg-type]


def modeled(module: Any, status: int) -> Any:
    """What the generated client returns for a declared error status."""
    response = httpx.Response(
        status,
        json={"error": "boom", "code": "X"},
        request=httpx.Request("POST", "http://sandbox/x"),
    )
    return module._parse_response(client=Client(base_url="http://sandbox"), response=response)


def patch(monkeypatch: pytest.MonkeyPatch, target: Any, name: str, result: Any, is_async: bool):
    if is_async:

        async def fake(*args: Any, **kwargs: Any) -> Any:
            return result
    else:

        def fake(*args: Any, **kwargs: Any) -> Any:
            return result

    monkeypatch.setattr(target, name, fake)


async def run(value: Any) -> Any:
    return await value if hasattr(value, "__await__") else value


CASES = [
    # (wrapper module, async?, generated module, patched name, call, new status, legacy status)
    (
        async_drive,
        True,
        delete_drives_mount_mount_path,
        "delete_drives_mount",
        lambda m: m.SandboxDrive(CONFIG).unmount("/mnt/x"),
        404,
        400,
    ),
    (
        sync_drive,
        False,
        delete_drives_mount_mount_path,
        "delete_drives_mount",
        lambda m: m.SyncSandboxDrive(CONFIG).unmount("/mnt/x"),
        404,
        400,
    ),
    (
        async_drive,
        True,
        post_drives_mount,
        "post_drives_mount",
        lambda m: m.SandboxDrive(CONFIG).mount("d", "/mnt/x"),
        507,
        409,
    ),
    (
        sync_drive,
        False,
        post_drives_mount,
        "post_drives_mount",
        lambda m: m.SyncSandboxDrive(CONFIG).mount("d", "/mnt/x"),
        507,
        409,
    ),
    (
        async_system,
        True,
        post_upgrade,
        "post_upgrade",
        lambda m: m.SandboxSystem(CONFIG).upgrade(),
        400,
        500,
    ),
    (
        sync_system,
        False,
        post_upgrade,
        "post_upgrade",
        lambda m: m.SyncSandboxSystem(CONFIG).upgrade(),
        400,
        500,
    ),
]


@pytest.mark.parametrize("wrapper,is_async,generated,name,call,new,legacy", CASES)
async def test_newly_declared_status_stays_typed(
    monkeypatch, wrapper, is_async, generated, name, call, new, legacy
):
    patch(monkeypatch, wrapper, name, modeled(generated, new), is_async)
    with pytest.raises(BlaxelError) as caught:
        await run(call(wrapper))
    assert caught.value.status_code == new


@pytest.mark.parametrize("wrapper,is_async,generated,name,call,new,legacy", CASES)
async def test_already_modeled_status_keeps_its_message(
    monkeypatch, wrapper, is_async, generated, name, call, new, legacy
):
    patch(monkeypatch, wrapper, name, modeled(generated, legacy), is_async)
    with pytest.raises(Exception, match="failed: boom") as caught:
        await run(call(wrapper))
    assert not isinstance(caught.value, BlaxelError)


def test_positional_env_keeps_its_place() -> None:
    # The callback fields were added last so existing positional calls still work.
    body = ProcessRequest("printenv MODE", {"MODE": "x"}).to_dict()  # type: ignore[arg-type]
    assert body["env"] == {"MODE": "x"}
    assert "callbackSecret" not in body
