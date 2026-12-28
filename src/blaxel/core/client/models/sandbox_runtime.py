from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.env import Env
    from ..models.port import Port
    from ..models.sandbox_runtime_extra_args import SandboxRuntimeExtraArgs


T = TypeVar("T", bound="SandboxRuntime")


@_attrs_define
class SandboxRuntime:
    """Runtime configuration defining how the sandbox VM is provisioned and its resource limits

    Attributes:
        disk_percent (int | Unset): Maximum share of the sandbox memory its filesystem can use, in percent (10-95). The
            filesystem is held in memory, so files written count against the sandbox memory. Defaults to 80. mk3.1 only.
            Immutable after creation. Example: 80.
        envs (list[Env] | Unset): Environment variables injected into the sandbox. Supports Kubernetes EnvVar format
            with valueFrom references.
        expires (str | Unset): Absolute expiration timestamp in ISO 8601 format when the sandbox will be deleted
            Example: 2025-12-31T23:59:59Z.
        extra_args (SandboxRuntimeExtraArgs | Unset): Extra arguments for kernel selection. Supported keys: 'iptables',
            'nfs' (mk3.0), 'tun', 'android' and 'landlock' (mk3.1). The android variant includes tun and iptables and cannot
            be combined with nfs. The landlock variant enables the Landlock LSM, includes tun and iptables, and cannot be
            combined with android or nfs. Android and landlock requests are rejected if routing selects mk3.0.
            'kernelExtensions' (mk3.1, android only for now) switches on the selected kernel's loadable modules and kernel
            tracing (eBPF, kprobes, perf); without it they are disabled, even for root. 'kernelPreview' (mk3.1) selects the
            preview kernel, the next kernel version offered before it becomes the default; it has the default kernel's
            features (iptables included), cannot be combined with landlock or nfs, and is rejected if routing selects mk3.0.
            Together with android it selects the android variant on the preview kernel (tun, iptables and a dedicated egress
            gateway included); without android it cannot be combined with tun or a dedicated egress gateway. Values:
            'enabled' or 'disabled'. Determines which kernel variant the workload runs on. Immutable after creation.
        image (str | Unset): Sandbox image to use. Can be a public Blaxel image (e.g., blaxel/base-image:latest) or a
            custom template image built with 'bl deploy'. Example: blaxel/base-image:latest.
        memory (int | Unset): Memory allocation in megabytes. Also determines CPU allocation (CPU cores = memory in MB /
            2048, e.g., 4096MB = 2 CPUs). Example: 4096.
        ports (list[Port] | Unset): Set of ports for a resource
        resolved_image (str | Unset): Build the image resolved to when the sandbox was created, as the image with its
            tag replaced by the build tag, followed by the build digest when one is recorded. Set by the platform at
            creation and kept while the instance runs; a value sent by a client is ignored. Example: blaxel/base-
            image:2026-11-10-4f2c1a.
        standby_grace_period_seconds (int | Unset): Seconds the sandbox gets after a SIGUSR2 to prepare before it goes
            to standby (scale to zero). The workload can say it is done earlier by writing to $BLAXEL_STANDBY_READY_FILE.
            Defaults to 0: no signal, immediate standby. Example: 10.
        termination_grace_period_seconds (int | Unset): Duration in seconds the pod needs to terminate gracefully.
            Defaults to 0 for immediate termination. Example: 30.
        ttl (str | Unset): Max-age from creation: the sandbox is deleted this long after it is created, regardless of
            activity (not an idle timeout). Units s, m, h, d, w (e.g., '30m', '24h', '7d', '2w'), minimum '5m'. For idle-
            based cleanup, use a lifecycle expiration policy of type ttl-idle. Example: 24h.
    """

    disk_percent: int | Unset = UNSET
    envs: list[Env] | Unset = UNSET
    expires: str | Unset = UNSET
    extra_args: SandboxRuntimeExtraArgs | Unset = UNSET
    image: str | Unset = UNSET
    memory: int | Unset = UNSET
    ports: list[Port] | Unset = UNSET
    resolved_image: str | Unset = UNSET
    standby_grace_period_seconds: int | Unset = UNSET
    termination_grace_period_seconds: int | Unset = UNSET
    ttl: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        disk_percent = self.disk_percent

        envs: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.envs, Unset):
            envs = []
            for envs_item_data in self.envs:
                if type(envs_item_data) is dict:
                    envs_item = envs_item_data
                else:
                    envs_item = envs_item_data.to_dict()
                envs.append(envs_item)

        expires = self.expires

        extra_args: dict[str, Any] | Unset = UNSET
        if (
            self.extra_args
            and not isinstance(self.extra_args, Unset)
            and not isinstance(self.extra_args, dict)
        ):
            extra_args = self.extra_args.to_dict()
        elif self.extra_args and isinstance(self.extra_args, dict):
            extra_args = self.extra_args

        image = self.image

        memory = self.memory

        ports: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.ports, Unset):
            ports = []
            for componentsschemas_ports_item_data in self.ports:
                if type(componentsschemas_ports_item_data) is dict:
                    componentsschemas_ports_item = componentsschemas_ports_item_data
                else:
                    componentsschemas_ports_item = componentsschemas_ports_item_data.to_dict()
                ports.append(componentsschemas_ports_item)

        resolved_image = self.resolved_image

        standby_grace_period_seconds = self.standby_grace_period_seconds

        termination_grace_period_seconds = self.termination_grace_period_seconds

        ttl = self.ttl

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if disk_percent is not UNSET:
            field_dict["diskPercent"] = disk_percent
        if envs is not UNSET:
            field_dict["envs"] = envs
        if expires is not UNSET:
            field_dict["expires"] = expires
        if extra_args is not UNSET:
            field_dict["extraArgs"] = extra_args
        if image is not UNSET:
            field_dict["image"] = image
        if memory is not UNSET:
            field_dict["memory"] = memory
        if ports is not UNSET:
            field_dict["ports"] = ports
        if resolved_image is not UNSET:
            field_dict["resolvedImage"] = resolved_image
        if standby_grace_period_seconds is not UNSET:
            field_dict["standbyGracePeriodSeconds"] = standby_grace_period_seconds
        if termination_grace_period_seconds is not UNSET:
            field_dict["terminationGracePeriodSeconds"] = termination_grace_period_seconds
        if ttl is not UNSET:
            field_dict["ttl"] = ttl

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.env import Env  # noqa: PLC0415
        from ..models.port import Port  # noqa: PLC0415
        from ..models.sandbox_runtime_extra_args import SandboxRuntimeExtraArgs  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        disk_percent = d.pop("diskPercent", d.pop("disk_percent", UNSET))

        envs = []
        _envs = d.pop("envs", UNSET)
        for envs_item_data in _envs or []:
            envs_item = Env.from_dict(envs_item_data)

            envs.append(envs_item)

        expires = d.pop("expires", UNSET)

        _extra_args = d.pop("extraArgs", d.pop("extra_args", UNSET))
        extra_args: SandboxRuntimeExtraArgs | Unset
        if isinstance(_extra_args, Unset):
            extra_args = UNSET
        else:
            extra_args = SandboxRuntimeExtraArgs.from_dict(_extra_args)

        image = d.pop("image", UNSET)

        memory = d.pop("memory", UNSET)

        ports = []
        _ports = d.pop("ports", UNSET)
        for componentsschemas_ports_item_data in _ports or []:
            componentsschemas_ports_item = Port.from_dict(componentsschemas_ports_item_data)

            ports.append(componentsschemas_ports_item)

        resolved_image = d.pop("resolvedImage", d.pop("resolved_image", UNSET))

        standby_grace_period_seconds = d.pop(
            "standbyGracePeriodSeconds", d.pop("standby_grace_period_seconds", UNSET)
        )

        termination_grace_period_seconds = d.pop(
            "terminationGracePeriodSeconds", d.pop("termination_grace_period_seconds", UNSET)
        )

        ttl = d.pop("ttl", UNSET)

        sandbox_runtime = cls(
            disk_percent=disk_percent,
            envs=envs,
            expires=expires,
            extra_args=extra_args,
            image=image,
            memory=memory,
            ports=ports,
            resolved_image=resolved_image,
            standby_grace_period_seconds=standby_grace_period_seconds,
            termination_grace_period_seconds=termination_grace_period_seconds,
            ttl=ttl,
        )

        sandbox_runtime.additional_properties = d
        return sandbox_runtime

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
