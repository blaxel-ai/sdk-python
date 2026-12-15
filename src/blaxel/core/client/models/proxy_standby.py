from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ProxyStandby")


@_attrs_define
class ProxyStandby:
    """Standby behavior applied by the platform proxy while a matching request waits on its upstream response headers.
    Preview: requires the sandbox-standby feature on the workspace (listed by GET /features once enabled).

        Attributes:
            after_seconds (int | Unset): Seconds a matching request must wait on its upstream response before the sandbox is
                put in standby. Defaults to 1. Example: 1.
            enabled (bool | Unset): Whether to put the sandbox in standby while a matching request waits on its upstream
                response Example: True.
    """

    after_seconds: int | Unset = UNSET
    enabled: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        after_seconds = self.after_seconds

        enabled = self.enabled

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if after_seconds is not UNSET:
            field_dict["afterSeconds"] = after_seconds
        if enabled is not UNSET:
            field_dict["enabled"] = enabled

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        after_seconds = d.pop("afterSeconds", d.pop("after_seconds", UNSET))

        enabled = d.pop("enabled", UNSET)

        proxy_standby = cls(
            after_seconds=after_seconds,
            enabled=enabled,
        )

        proxy_standby.additional_properties = d
        return proxy_standby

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
