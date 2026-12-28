from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.delete_workspace_service_account_response_200_revoked import (
        DeleteWorkspaceServiceAccountResponse200Revoked,
    )


T = TypeVar("T", bound="DeleteWorkspaceServiceAccountResponse200")


@_attrs_define
class DeleteWorkspaceServiceAccountResponse200:
    """
    Attributes:
        client_id (str | Unset): Service account client ID
        created_at (str | Unset): Creation timestamp
        description (str | Unset): Service account description
        name (str | Unset): Service account name
        revoked (DeleteWorkspaceServiceAccountResponse200Revoked | Unset): Only with cascade. What was revoked along
            with this service account.
        updated_at (str | Unset): Last update timestamp
    """

    client_id: str | Unset = UNSET
    created_at: str | Unset = UNSET
    description: str | Unset = UNSET
    name: str | Unset = UNSET
    revoked: DeleteWorkspaceServiceAccountResponse200Revoked | Unset = UNSET
    updated_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        client_id = self.client_id

        created_at = self.created_at

        description = self.description

        name = self.name

        revoked: dict[str, Any] | Unset = UNSET
        if (
            self.revoked
            and not isinstance(self.revoked, Unset)
            and not isinstance(self.revoked, dict)
        ):
            revoked = self.revoked.to_dict()
        elif self.revoked and isinstance(self.revoked, dict):
            revoked = self.revoked

        updated_at = self.updated_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if client_id is not UNSET:
            field_dict["client_id"] = client_id
        if created_at is not UNSET:
            field_dict["created_at"] = created_at
        if description is not UNSET:
            field_dict["description"] = description
        if name is not UNSET:
            field_dict["name"] = name
        if revoked is not UNSET:
            field_dict["revoked"] = revoked
        if updated_at is not UNSET:
            field_dict["updated_at"] = updated_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.delete_workspace_service_account_response_200_revoked import (
            DeleteWorkspaceServiceAccountResponse200Revoked,
        )  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        client_id = d.pop("client_id", UNSET)

        created_at = d.pop("created_at", UNSET)

        description = d.pop("description", UNSET)

        name = d.pop("name", UNSET)

        _revoked = d.pop("revoked", UNSET)
        revoked: DeleteWorkspaceServiceAccountResponse200Revoked | Unset
        if isinstance(_revoked, Unset):
            revoked = UNSET
        else:
            revoked = DeleteWorkspaceServiceAccountResponse200Revoked.from_dict(_revoked)

        updated_at = d.pop("updated_at", UNSET)

        delete_workspace_service_account_response_200 = cls(
            client_id=client_id,
            created_at=created_at,
            description=description,
            name=name,
            revoked=revoked,
            updated_at=updated_at,
        )

        delete_workspace_service_account_response_200.additional_properties = d
        return delete_workspace_service_account_response_200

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
