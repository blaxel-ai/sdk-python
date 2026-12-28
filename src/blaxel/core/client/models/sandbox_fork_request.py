from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.env import Env
    from ..models.metadata_labels import MetadataLabels
    from ..models.sandbox_lifecycle import SandboxLifecycle
    from ..models.volume_attachment import VolumeAttachment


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
            labels (MetadataLabels | Unset): Key-value pairs for organizing and filtering resources. Labels can be used to
                categorize resources by environment, project, team, or any custom taxonomy.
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
            volumes (list[VolumeAttachment] | Unset): Volumes the fork has, written like a sandbox's spec.volumes. When
                omitted, the fork is an exact copy of its source and gets a copy of every ephemeral volume. When set, the fork
                gets a copy of only the ephemeral volumes listed, and an empty list keeps none; a volume left out is empty in
                the fork, its mount path a plain directory of its root filesystem. Each entry names a volume of the source (a
                running sandbox, or the snapshot the fork is made from); mountPath and sizeMb may be omitted and, when given,
                must be the source's. Persistent volumes follow the source, and a persistent volume is attached to one sandbox
                at a time: when another sandbox holds one, as a running source does, the fork is refused with 409
                RESOURCE_IN_USE before anything is created. Only valid when targetType is sandbox.
    """

    target_name: str
    target_type: str
    custom_domain: str | Unset = UNSET
    envs: list[Env] | Unset = UNSET
    labels: MetadataLabels | Unset = UNSET
    lifecycle: SandboxLifecycle | Unset = UNSET
    port: int | Unset = UNSET
    prefix: str | Unset = UNSET
    snapshot_id: str | Unset = UNSET
    traffic: int | Unset = UNSET
    volumes: list[VolumeAttachment] | Unset = UNSET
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

        labels: dict[str, Any] | Unset = UNSET
        if self.labels and not isinstance(self.labels, Unset) and not isinstance(self.labels, dict):
            labels = self.labels.to_dict()
        elif self.labels and isinstance(self.labels, dict):
            labels = self.labels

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

        volumes: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.volumes, Unset):
            volumes = []
            for volumes_item_data in self.volumes:
                if type(volumes_item_data) is dict:
                    volumes_item = volumes_item_data
                else:
                    volumes_item = volumes_item_data.to_dict()
                volumes.append(volumes_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "targetName": target_name,
                "targetType": target_type,
            }
        )
        if custom_domain is not UNSET:
            field_dict["customDomain"] = custom_domain
        if envs is not UNSET:
            field_dict["envs"] = envs
        if labels is not UNSET:
            field_dict["labels"] = labels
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
        if volumes is not UNSET:
            field_dict["volumes"] = volumes

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.env import Env  # noqa: PLC0415
        from ..models.metadata_labels import MetadataLabels  # noqa: PLC0415
        from ..models.sandbox_lifecycle import SandboxLifecycle  # noqa: PLC0415
        from ..models.volume_attachment import VolumeAttachment  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        target_name = d.pop("targetName") if "targetName" in d else d.pop("target_name")

        target_type = d.pop("targetType") if "targetType" in d else d.pop("target_type")

        custom_domain = d.pop("customDomain", d.pop("custom_domain", UNSET))

        envs = []
        _envs = d.pop("envs", UNSET)
        for envs_item_data in _envs or []:
            envs_item = Env.from_dict(envs_item_data)

            envs.append(envs_item)

        _labels = d.pop("labels", UNSET)
        labels: MetadataLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = MetadataLabels.from_dict(_labels)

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

        volumes = []
        _volumes = d.pop("volumes", UNSET)
        for volumes_item_data in _volumes or []:
            volumes_item = VolumeAttachment.from_dict(volumes_item_data)

            volumes.append(volumes_item)

        sandbox_fork_request = cls(
            target_name=target_name,
            target_type=target_type,
            custom_domain=custom_domain,
            envs=envs,
            labels=labels,
            lifecycle=lifecycle,
            port=port,
            prefix=prefix,
            snapshot_id=snapshot_id,
            traffic=traffic,
            volumes=volumes,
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
