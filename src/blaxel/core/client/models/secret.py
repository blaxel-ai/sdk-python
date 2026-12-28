from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.secret_status import SecretStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.secret_encryption_context import SecretEncryptionContext


T = TypeVar("T", bound="Secret")


@_attrs_define
class Secret:
    """Workspace secret: a named value the platform keeps for the workspace. Values are write-only and can never be read
    back. Every upsert that carries a value stores a new immutable version and the latest one is resolved at runtime.
    One use is proxy routing, where a rule references the secret as {{SECRET:name}}. A secret can be restricted to
    destinations; with none it can be used toward any destination.

        Attributes:
            name (str): Case-sensitive secret name
            created_at (str | Unset): The date and time when the secret was first created
            destinations (list[str] | Unset): Destinations the secret resolves for, same syntax as routing destinations: a
                host, optionally followed by a path glob. The secret is never substituted toward any other destination. A new
                secret without destinations goes to ["*"], every host. An update without destinations keeps the current ones.
                Example: ["api.stripe.com", "api.example.com/v1/*"].
            encryption_context (SecretEncryptionContext | Unset): Encryption context the value was encrypted with, only with
                a KMS you registered. Your key decrypts only with the same context. A value is a fixed string or exactly one of
                {{request.host}}, {{request.method}}, {{workspace.id}}, {{workspace.name}}, {{sandbox}}, {{account}}, which the
                proxy fills in for each request. {{account}} is filled in only by a proxy deployed for your workspace. Write-
                only. Example: {"host": "{{request.host}}"}.
            kms (str | Unset): KMS whose key encrypts the value. "default" (Blaxel's key) takes the value in clear. A KMS
                you registered takes the base64 ciphertext your key returned, which Blaxel stores and never reads. A new secret
                without one uses "default"; an update without one keeps the current one. Example: default.
            note (str | Unset): Free-text note for the people who manage the secret: how to rotate it, who owns it, where
                the value comes from. Never put the secret value or any credential here: unlike the value, the note is stored
                readable and returned by the API. At most 2000 characters. On an upsert, leaving the field out keeps the stored
                note; an empty string removes it. The note of a secret that exists can be changed alone, without sending the
                value: an upsert with only name and note changes the note and nothing else. It stores no new version of the
                value and leaves updatedAt as it is.
            status (SecretStatus | Unset): Delivery of the latest change to every region. Absent once every region applied
                it; PENDING while a region has not yet; DEGRADED when a region has been behind for more than 15 minutes;
                DELETING for a deleted secret not yet removed from every region.
            updated_at (str | Unset): The date and time of the latest version
            value (str | Unset): Secret value. Write-only, never returned by the API. Required on every upsert except one:
                to change only the note of a secret that exists, send name and note alone, without value or destinations.
    """

    name: str
    created_at: str | Unset = UNSET
    destinations: list[str] | Unset = UNSET
    encryption_context: SecretEncryptionContext | Unset = UNSET
    kms: str | Unset = UNSET
    note: str | Unset = UNSET
    status: SecretStatus | Unset = UNSET
    updated_at: str | Unset = UNSET
    value: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        name = self.name

        created_at = self.created_at

        destinations: list[str] | Unset = UNSET
        if not isinstance(self.destinations, Unset):
            destinations = self.destinations

        encryption_context: dict[str, Any] | Unset = UNSET
        if (
            self.encryption_context
            and not isinstance(self.encryption_context, Unset)
            and not isinstance(self.encryption_context, dict)
        ):
            encryption_context = self.encryption_context.to_dict()
        elif self.encryption_context and isinstance(self.encryption_context, dict):
            encryption_context = self.encryption_context

        kms = self.kms

        note = self.note

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        updated_at = self.updated_at

        value = self.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
            }
        )
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if destinations is not UNSET:
            field_dict["destinations"] = destinations
        if encryption_context is not UNSET:
            field_dict["encryptionContext"] = encryption_context
        if kms is not UNSET:
            field_dict["kms"] = kms
        if note is not UNSET:
            field_dict["note"] = note
        if status is not UNSET:
            field_dict["status"] = status
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at
        if value is not UNSET:
            field_dict["value"] = value

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.secret_encryption_context import SecretEncryptionContext  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name")

        created_at = d.pop("createdAt", d.pop("created_at", UNSET))

        destinations = cast(list[str], d.pop("destinations", UNSET))

        _encryption_context = d.pop("encryptionContext", d.pop("encryption_context", UNSET))
        encryption_context: SecretEncryptionContext | Unset
        if isinstance(_encryption_context, Unset):
            encryption_context = UNSET
        else:
            encryption_context = SecretEncryptionContext.from_dict(_encryption_context)

        kms = d.pop("kms", UNSET)

        note = d.pop("note", UNSET)

        _status = d.pop("status", UNSET)
        status: SecretStatus | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = SecretStatus(_status)

        updated_at = d.pop("updatedAt", d.pop("updated_at", UNSET))

        value = d.pop("value", UNSET)

        secret = cls(
            name=name,
            created_at=created_at,
            destinations=destinations,
            encryption_context=encryption_context,
            kms=kms,
            note=note,
            status=status,
            updated_at=updated_at,
            value=value,
        )

        secret.additional_properties = d
        return secret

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
