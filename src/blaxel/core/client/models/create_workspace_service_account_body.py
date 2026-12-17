from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.create_workspace_service_account_body_role import (
    CreateWorkspaceServiceAccountBodyRole,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="CreateWorkspaceServiceAccountBody")


@_attrs_define
class CreateWorkspaceServiceAccountBody:
    """
    Attributes:
        name (str): Service account name
        description (str | Unset): Service account description
        role (CreateWorkspaceServiceAccountBodyRole | Unset): Role of the service account in the workspace. Defaults to
            admin on creation; unchanged on update when omitted.
    """

    name: str
    description: str | Unset = UNSET
    role: CreateWorkspaceServiceAccountBodyRole | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        description = self.description

        role: str | Unset = UNSET
        if not isinstance(self.role, Unset):
            role = self.role.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if description is not UNSET:
            field_dict["description"] = description
        if role is not UNSET:
            field_dict["role"] = role

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name", UNSET)

        description = d.pop("description", UNSET)

        _role = d.pop("role", UNSET)
        role: CreateWorkspaceServiceAccountBodyRole | Unset
        if isinstance(_role, Unset) or _role == "":
            role = UNSET
        else:
            role = CreateWorkspaceServiceAccountBodyRole(_role)

        create_workspace_service_account_body = cls(
            name=name,
            description=description,
            role=role,
        )

        create_workspace_service_account_body.additional_properties = d
        return create_workspace_service_account_body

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
