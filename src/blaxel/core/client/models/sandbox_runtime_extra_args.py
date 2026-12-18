from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="SandboxRuntimeExtraArgs")


@_attrs_define
class SandboxRuntimeExtraArgs:
    """Extra arguments for kernel selection. Supported keys: 'iptables', 'nfs' (mk3.0), 'tun', 'android' and 'landlock'
    (mk3.1). The android variant includes tun and iptables and cannot be combined with nfs. The landlock variant enables
    the Landlock LSM, includes tun and iptables, and cannot be combined with android or nfs. Android and landlock
    requests are rejected if routing selects mk3.0. 'kernelExtensions' (mk3.1, android only for now) switches on the
    selected kernel's loadable modules and kernel tracing (eBPF, kprobes, perf); without it they are disabled, even for
    root. 'kernelPreview' (mk3.1) selects the preview kernel, the next kernel version offered before it becomes the
    default; it has the default kernel's features (iptables included), cannot be combined with landlock or nfs, and is
    rejected if routing selects mk3.0. Together with android it selects the android variant on the preview kernel (tun,
    iptables and a dedicated egress gateway included); without android it cannot be combined with tun or a dedicated
    egress gateway. Values: 'enabled' or 'disabled'. Determines which kernel variant the workload runs on. Immutable
    after creation.

    """

    additional_properties: dict[str, str] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        sandbox_runtime_extra_args = cls()

        sandbox_runtime_extra_args.additional_properties = d
        return sandbox_runtime_extra_args

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> str:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: str) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
