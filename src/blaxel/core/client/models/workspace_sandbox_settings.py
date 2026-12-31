from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.workspace_sandbox_settings_proxy_mode import WorkspaceSandboxSettingsProxyMode
from ..types import UNSET, Unset

T = TypeVar("T", bound="WorkspaceSandboxSettings")


@_attrs_define
class WorkspaceSandboxSettings:
    """Workspace-wide sandbox configuration that applies to all sandbox deployments in the workspace.

    Attributes:
        disable_process_logging (bool | Unset): When true, sandbox deployments in this workspace set
            SANDBOX_DISABLE_PROCESS_LOGGING=true to disable per-process stdout/stderr logging. Requires sandbox-api
            v0.2.28+.
        proxy_mode (WorkspaceSandboxSettingsProxyMode | Unset): How sandboxes of this workspace use the network proxy.
            "default": a sandbox runs through the proxy only when it sets network proxy settings (spec.network.proxy or
            domain filters). "forced": every sandbox created in the workspace runs through the proxy, including one that
            sets no network proxy settings, and gets the "proxy" firewall ruleset (spec.network.firewall.rulesets) whatever
            it asks for: outbound traffic that does not go through the proxy is dropped, except to private addresses. That
            covers non-HTTP traffic, destinations listed in spec.network.proxy.bypass, and a sandbox whose proxy variables
            were changed. An update cannot take a sandbox off the proxy. A sandbox is forked only to another sandbox, and
            only when it already runs through the proxy behind the "proxy" firewall ruleset: its fork is then forced too and
            starts with the same firewall. Every other fork is refused: a fork to an application, and a fork of a sandbox
            that does not run through the proxy, has no "proxy" firewall ruleset or has an egress gateway, such as one
            created before the mode. A sandbox created in the workspace cannot name an egress gateway
            (spec.network.egress.gateway), whose traffic would not go through the proxy: the creation is refused. Sandboxes
            that already exist when the mode changes are left as they are. A change of mode can take a few minutes to reach
            sandbox creation: a sandbox created in that time may still follow the previous mode, and it keeps what it was
            created with, so read its spec.network.proxy.forced to check. "lockdown": an emergency stop. The workspace's
            dedicated proxies are stopped (their workloads are removed, the proxies and their settings are kept) and nothing
            deploys one; a sandbox with network proxy settings (spec.network.proxy) is refused when it is created or
            updated, never run without its proxy, and going back to another mode deploys the stopped proxies again. "off" is
            the former name of "lockdown": it is still accepted, and a workspace saved with it returns it until its next
            update. Preview: "lockdown" requires dedicated proxies to be enabled for the workspace. Left out of an update,
            the stored mode is kept: send "default" to go back. Example: forced.
    """

    disable_process_logging: bool | Unset = UNSET
    proxy_mode: WorkspaceSandboxSettingsProxyMode | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        disable_process_logging = self.disable_process_logging

        proxy_mode: str | Unset = UNSET
        if not isinstance(self.proxy_mode, Unset):
            proxy_mode = self.proxy_mode.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if disable_process_logging is not UNSET:
            field_dict["disableProcessLogging"] = disable_process_logging
        if proxy_mode is not UNSET:
            field_dict["proxyMode"] = proxy_mode

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        disable_process_logging = d.pop(
            "disableProcessLogging", d.pop("disable_process_logging", UNSET)
        )

        _proxy_mode = d.pop("proxyMode", d.pop("proxy_mode", UNSET))
        proxy_mode: WorkspaceSandboxSettingsProxyMode | Unset
        if isinstance(_proxy_mode, Unset) or _proxy_mode == "":
            proxy_mode = UNSET
        else:
            proxy_mode = WorkspaceSandboxSettingsProxyMode(_proxy_mode)

        workspace_sandbox_settings = cls(
            disable_process_logging=disable_process_logging,
            proxy_mode=proxy_mode,
        )

        workspace_sandbox_settings.additional_properties = d
        return workspace_sandbox_settings

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
