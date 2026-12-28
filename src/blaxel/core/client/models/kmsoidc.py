from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="KMSOIDC")


@_attrs_define
class KMSOIDC:
    """Identity the proxy presents to assume your role. Register the issuer as an OpenID Connect identity provider in your
    AWS account, with the audience as client ID, and let the role accept only tokens whose aud is the audience and whose
    sub matches subject, compared with StringLike.

        Attributes:
            audience (str | Unset): Audience of the token Example: sts.amazonaws.com.
            issuer (str | Unset): URL of the OIDC issuer that signs the proxy's token Example: https://oidc.api.blaxel.ai.
            subject (str | Unset): Pattern the sub claim of the token matches, for a StringLike condition, where * stands
                for any value. It matches every proxy of this workspace, including one created later, and no other workload:
                trust it to let every proxy of the workspace decrypt. Each proxy's token names the proxy's key as model and its
                deployment ID as deployment, so a policy can also name one proxy alone. A proxy deleted and created again gets a
                new deployment ID. Example: v=1:org=<account id>:team=<workspace
                id>:model=*:deployment=*:environment=*:type=proxies.
    """

    audience: str | Unset = UNSET
    issuer: str | Unset = UNSET
    subject: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        audience = self.audience

        issuer = self.issuer

        subject = self.subject

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if audience is not UNSET:
            field_dict["audience"] = audience
        if issuer is not UNSET:
            field_dict["issuer"] = issuer
        if subject is not UNSET:
            field_dict["subject"] = subject

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        audience = d.pop("audience", UNSET)

        issuer = d.pop("issuer", UNSET)

        subject = d.pop("subject", UNSET)

        kmsoidc = cls(
            audience=audience,
            issuer=issuer,
            subject=subject,
        )

        kmsoidc.additional_properties = d
        return kmsoidc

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
