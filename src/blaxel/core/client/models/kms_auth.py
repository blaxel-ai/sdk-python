from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.kms_auth_type import KMSAuthType
from ..types import UNSET, Unset

T = TypeVar("T", bound="KMSAuth")


@_attrs_define
class KMSAuth:
    """How the proxy authenticates to your key. Only OIDC federation: the proxy presents a short-lived token and assumes
    roleArn in your account. There is no static key.

        Attributes:
            type_ (KMSAuthType): Authentication type
            role_arn (str | Unset): ARN of the role, in your account, allowed to decrypt with the key. It is the only part
                of a KMS that can be changed. Example: arn:aws:iam::111122223333:role/acme-agent-secrets.
    """

    type_: KMSAuthType
    role_arn: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_.value

        role_arn = self.role_arn

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
            }
        )
        if role_arn is not UNSET:
            field_dict["roleArn"] = role_arn

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        type_ = KMSAuthType(d.pop("type") if "type" in d else d.pop("type_"))

        role_arn = d.pop("roleArn", d.pop("role_arn", UNSET))

        kms_auth = cls(
            type_=type_,
            role_arn=role_arn,
        )

        kms_auth.additional_properties = d
        return kms_auth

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
