from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.kms_provider import KMSProvider
from ..models.kms_status import KMSStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.kms_auth import KMSAuth
    from ..models.kmsoidc import KMSOIDC


T = TypeVar("T", bound="KMS")


@_attrs_define
class KMS:
    """KMS: a key that encrypts workspace secrets. Every workspace has "default", managed by Blaxel. A workspace can
    register its own AWS KMS key to store secrets it encrypted itself: Blaxel stores the ciphertext and never reads it,
    and only the proxy decrypts it, with your key, when a request needs it.

        Attributes:
            name (str): Name of the KMS, unique in the workspace. Lowercase letters, digits and hyphens.
            provider (KMSProvider): Provider of the key. aws-kms is an AWS KMS key of your account, blaxel-kms the built-in
                default. It cannot be changed once set.
            auth (KMSAuth | Unset): How the proxy authenticates to your key. Only OIDC federation: the proxy presents a
                short-lived token and assumes roleArn in your account. There is no static key.
            created_at (str | Unset): The date and time when the KMS was created
            id (str | Unset): Identifier of the KMS
            key_arn (str | Unset): ARN of the KMS key that encrypts the secrets. Required with provider aws-kms. It cannot
                be changed once set. Example: arn:aws:kms:us-east-1:111122223333:key/1234abcd-12ab-34cd-56ef-1234567890ab.
            oidc (KMSOIDC | Unset): Identity the proxy presents to assume your role. Register the issuer as an OpenID
                Connect identity provider in your AWS account, with the audience as client ID, and let the role accept only
                tokens whose aud is the audience and whose sub matches subject, compared with StringLike.
            status (KMSStatus | Unset): Whether a proxy reached the key. Absent when it did, and for the default KMS.
                PENDING for your own key until a proxy has decrypted a secret with it through the role in auth.roleArn: Blaxel
                never calls your key, so a role or a trust policy that does not work stays PENDING. Changing auth.roleArn makes
                it PENDING again.
            updated_at (str | Unset): The date and time of the latest change
    """

    name: str
    provider: KMSProvider
    auth: KMSAuth | Unset = UNSET
    created_at: str | Unset = UNSET
    id: str | Unset = UNSET
    key_arn: str | Unset = UNSET
    oidc: KMSOIDC | Unset = UNSET
    status: KMSStatus | Unset = UNSET
    updated_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        name = self.name

        provider = self.provider.value

        auth: dict[str, Any] | Unset = UNSET
        if self.auth and not isinstance(self.auth, Unset) and not isinstance(self.auth, dict):
            auth = self.auth.to_dict()
        elif self.auth and isinstance(self.auth, dict):
            auth = self.auth

        created_at = self.created_at

        id = self.id

        key_arn = self.key_arn

        oidc: dict[str, Any] | Unset = UNSET
        if self.oidc and not isinstance(self.oidc, Unset) and not isinstance(self.oidc, dict):
            oidc = self.oidc.to_dict()
        elif self.oidc and isinstance(self.oidc, dict):
            oidc = self.oidc

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        updated_at = self.updated_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "provider": provider,
            }
        )
        if auth is not UNSET:
            field_dict["auth"] = auth
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if id is not UNSET:
            field_dict["id"] = id
        if key_arn is not UNSET:
            field_dict["keyArn"] = key_arn
        if oidc is not UNSET:
            field_dict["oidc"] = oidc
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.kms_auth import KMSAuth  # noqa: PLC0415
        from ..models.kmsoidc import KMSOIDC  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name")

        provider = KMSProvider(d.pop("provider"))

        _auth = d.pop("auth", UNSET)
        auth: KMSAuth | Unset
        if isinstance(_auth, Unset):
            auth = UNSET
        else:
            auth = KMSAuth.from_dict(_auth)

        created_at = d.pop("createdAt", d.pop("created_at", UNSET))

        id = d.pop("id", UNSET)

        key_arn = d.pop("keyArn", d.pop("key_arn", UNSET))

        _oidc = d.pop("oidc", UNSET)
        oidc: KMSOIDC | Unset
        if isinstance(_oidc, Unset):
            oidc = UNSET
        else:
            oidc = KMSOIDC.from_dict(_oidc)

        _status = d.pop("status", UNSET)
        status: KMSStatus | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = KMSStatus(_status)

        updated_at = d.pop("updatedAt", d.pop("updated_at", UNSET))

        kms = cls(
            name=name,
            provider=provider,
            auth=auth,
            created_at=created_at,
            id=id,
            key_arn=key_arn,
            oidc=oidc,
            status=status,
            updated_at=updated_at,
        )

        kms.additional_properties = d
        return kms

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
