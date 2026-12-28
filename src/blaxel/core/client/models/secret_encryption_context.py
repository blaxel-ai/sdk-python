from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="SecretEncryptionContext")


@_attrs_define
class SecretEncryptionContext:
    """Encryption context the value was encrypted with, only with a KMS you registered. Your key decrypts only with the
    same context. A value is a fixed string or exactly one of {{request.host}}, {{request.method}}, {{workspace.id}},
    {{workspace.name}}, {{sandbox}}, {{account}}, which the proxy fills in for each request. {{account}} is filled in
    only by a proxy deployed for your workspace. Write-only.

        Example:
            {"host": "{{request.host}}"}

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
        secret_encryption_context = cls()

        secret_encryption_context.additional_properties = d
        return secret_encryption_context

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
