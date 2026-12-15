from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.env import Env
    from ..models.sandbox_lifecycle import SandboxLifecycle


T = TypeVar("T", bound="SandboxForkRequest")


@_attrs_define
class SandboxForkRequest:
    """Request body for forking a sandbox into an application. Creates a new application or adds a canary revision to an
    existing one.

        Attributes:
            target_name (str): Name of the target application to create or update Example: my-app.
            target_type (str): Target resource type to fork into Example: application.
            custom_domain (str | Unset): Custom domain for the application
            envs (list[Env] | Unset): Environment variables the fork runs with, on top of the ones the source has. A
                variable the source already carries takes this value in the fork, one it does not is added, and every other
                variable of the source is kept.
            lifecycle (SandboxLifecycle | Unset): Lifecycle configuration controlling automatic sandbox deletion based on
                idle time, max age, or specific dates
            port (int | Unset): Port to expose from the sandbox Example: 8080.
            prefix (str | Unset): URL prefix for the application
            snapshot_id (str | Unset): Snapshot ID to fork from. When set, the fork is created from that existing snapshot
                (and an application revision references it). When omitted, a fork to a sandbox copies the source sandbox's live
                state directly and no snapshot is persisted; a fork to an application still takes a snapshot, since its revision
                references one.
            traffic (int | Unset): Traffic percentage for canary deployment (0-100). When set on an existing target, creates
                a new revision with this traffic percentage. Example: 10.
    """

    target_name: str
    target_type: str
    custom_domain: str | Unset = UNSET
    envs: list[Env] | Unset = UNSET
    lifecycle: SandboxLifecycle | Unset = UNSET
    port: int | Unset = UNSET
    prefix: str | Unset = UNSET
    snapshot_id: str | Unset = UNSET
    traffic: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        target_name = self.target_name

        target_type = self.target_type

        custom_domain = self.custom_domain

        envs: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.envs, Unset):
            envs = []
            for envs_item_data in self.envs:
                if type(envs_item_data) is dict:
                    envs_item = envs_item_data
                else:
                    envs_item = envs_item_data.to_dict()
                envs.append(envs_item)

        lifecycle: dict[str, Any] | Unset = UNSET
        if (
            self.lifecycle
            and not isinstance(self.lifecycle, Unset)
            and not isinstance(self.lifecycle, dict)
        ):
            lifecycle = self.lifecycle.to_dict()
        elif self.lifecycle and isinstance(self.lifecycle, dict):
            lifecycle = self.lifecycle

        port = self.port

        prefix = self.prefix

        snapshot_id = self.snapshot_id

        traffic = self.traffic

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if target_name is not UNSET:
            field_dict["targetName"] = target_name
        if target_type is not UNSET:
            field_dict["targetType"] = target_type
        if custom_domain is not UNSET:
            field_dict["customDomain"] = custom_domain
        if envs is not UNSET:
            field_dict["envs"] = envs
        if lifecycle is not UNSET:
            field_dict["lifecycle"] = lifecycle
        if port is not UNSET:
            field_dict["port"] = port
        if prefix is not UNSET:
            field_dict["prefix"] = prefix
        if snapshot_id is not UNSET:
            field_dict["snapshotId"] = snapshot_id
        if traffic is not UNSET:
            field_dict["traffic"] = traffic

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.env import Env  # noqa: PLC0415
        from ..models.sandbox_lifecycle import SandboxLifecycle  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        target_name = d.pop("targetName", d.pop("target_name", UNSET))

        target_type = d.pop("targetType", d.pop("target_type", UNSET))

        custom_domain = d.pop("customDomain", d.pop("custom_domain", UNSET))

        envs = []
        _envs = d.pop("envs", UNSET)
        for envs_item_data in _envs or []:
            envs_item = Env.from_dict(envs_item_data)

            envs.append(envs_item)

        _lifecycle = d.pop("lifecycle", UNSET)
        lifecycle: SandboxLifecycle | Unset
        if isinstance(_lifecycle, Unset):
            lifecycle = UNSET
        else:
            lifecycle = SandboxLifecycle.from_dict(_lifecycle)

        port = d.pop("port", UNSET)

        prefix = d.pop("prefix", UNSET)

        snapshot_id = d.pop("snapshotId", d.pop("snapshot_id", UNSET))

        traffic = d.pop("traffic", UNSET)

        sandbox_fork_request = cls(
            target_name=target_name,
            target_type=target_type,
            custom_domain=custom_domain,
            envs=envs,
            lifecycle=lifecycle,
            port=port,
            prefix=prefix,
            snapshot_id=snapshot_id,
            traffic=traffic,
        )

        sandbox_fork_request.additional_properties = d
        return sandbox_fork_request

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
