from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ProxySecretRef")


@_attrs_define
class ProxySecretRef:
    """Reference from a routing rule to a workspace secret, with how long the proxy keeps its decrypted value in memory.
    Decrypted values are never written to disk, and deleting or updating the secret drops them from every proxy whatever
    the TTL. (not yet supported)

        Attributes:
            name (str): Name of the workspace secret, as referenced in this rule's headers/body with {{SECRET:name}}
                Example: stripe-key.
            ttl (str | Unset): How long the proxy keeps the decrypted value in memory after using it. A duration such as 10m
                or 1h (at most 24h), 0s to decrypt on every request, or session to keep it for the life of the sandbox's proxy
                session. Defaults to 10m. Example: 10m.
    """

    name: str
    ttl: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        ttl = self.ttl

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
            }
        )
        if ttl is not UNSET:
            field_dict["ttl"] = ttl

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name")

        ttl = d.pop("ttl", UNSET)

        proxy_secret_ref = cls(
            name=name,
            ttl=ttl,
        )

        proxy_secret_ref.additional_properties = d
        return proxy_secret_ref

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
