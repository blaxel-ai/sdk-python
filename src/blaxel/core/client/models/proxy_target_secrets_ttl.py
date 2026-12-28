from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="ProxyTargetSecretsTtl")


@_attrs_define
class ProxyTargetSecretsTtl:
    """How long the proxy keeps the decrypted value of each of this rule's secrets in memory, by secret name. A duration
    such as 10m or 1h (at most 24h), 0s to decrypt on every request, or session to keep it for the life of the sandbox's
    proxy session. A secret not listed keeps the default, 10m. (not yet supported)

        Example:
            {"stripe-key": "0s"}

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
        proxy_target_secrets_ttl = cls()

        proxy_target_secrets_ttl.additional_properties = d
        return proxy_target_secrets_ttl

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
