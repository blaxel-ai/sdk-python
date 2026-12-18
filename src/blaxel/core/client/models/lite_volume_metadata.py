from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="LiteVolumeMetadata")


@_attrs_define
class LiteVolumeMetadata:
    """Compact metadata for a Volume, returned in listing responses.

    Attributes:
        created_at (str | Unset):
        created_by (str | Unset): User or service account that created the volume.
        display_name (str | Unset):
        external_id (str | Unset): Caller-owned identifier for external lookups.
        name (str | Unset):
        updated_at (str | Unset):
        updated_by (str | Unset): User or service account that last updated the volume.
    """

    created_at: str | Unset = UNSET
    created_by: str | Unset = UNSET
    display_name: str | Unset = UNSET
    external_id: str | Unset = UNSET
    name: str | Unset = UNSET
    updated_at: str | Unset = UNSET
    updated_by: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at = self.created_at

        created_by = self.created_by

        display_name = self.display_name

        external_id = self.external_id

        name = self.name

        updated_at = self.updated_at

        updated_by = self.updated_by

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if created_by is not UNSET:
            field_dict["createdBy"] = created_by
        if display_name is not UNSET:
            field_dict["displayName"] = display_name
        if external_id is not UNSET:
            field_dict["externalId"] = external_id
        if name is not UNSET:
            field_dict["name"] = name
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at
        if updated_by is not UNSET:
            field_dict["updatedBy"] = updated_by

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        created_at = d.pop("createdAt", d.pop("created_at", UNSET))

        created_by = d.pop("createdBy", d.pop("created_by", UNSET))

        display_name = d.pop("displayName", d.pop("display_name", UNSET))

        external_id = d.pop("externalId", d.pop("external_id", UNSET))

        name = d.pop("name", UNSET)

        updated_at = d.pop("updatedAt", d.pop("updated_at", UNSET))

        updated_by = d.pop("updatedBy", d.pop("updated_by", UNSET))

        lite_volume_metadata = cls(
            created_at=created_at,
            created_by=created_by,
            display_name=display_name,
            external_id=external_id,
            name=name,
            updated_at=updated_at,
            updated_by=updated_by,
        )

        lite_volume_metadata.additional_properties = d
        return lite_volume_metadata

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
