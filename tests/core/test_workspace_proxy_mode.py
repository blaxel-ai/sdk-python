"""A workspace is read whatever proxy mode the API returns for it.

The generated enum raises ValueError on a value it does not list, which fails
the read of the whole workspace. Every mode the API can return must be listed.
"""

import pytest

from blaxel.core.client.models import Workspace
from blaxel.core.client.models.workspace_sandbox_settings_proxy_mode import (
    WorkspaceSandboxSettingsProxyMode,
)


def _workspace(mode: str) -> dict:
    return {"name": "my-workspace", "runtime": {"sandbox": {"proxyMode": mode}}}


@pytest.mark.parametrize("mode", ["default", "forced", "lockdown", "off"])
def test_workspace_is_read_in_every_proxy_mode(mode: str):
    workspace = Workspace.from_dict(_workspace(mode))

    assert workspace is not None
    proxy_mode = workspace.runtime.sandbox.proxy_mode
    assert proxy_mode == WorkspaceSandboxSettingsProxyMode(mode)
    assert workspace.to_dict()["runtime"]["sandbox"]["proxyMode"] == mode


def test_lockdown_is_a_proxy_mode():
    assert WorkspaceSandboxSettingsProxyMode.LOCKDOWN.value == "lockdown"
