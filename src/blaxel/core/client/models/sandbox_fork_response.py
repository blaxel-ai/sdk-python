from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.sandbox_fork_response_type import SandboxForkResponseType
from ..types import UNSET, Unset

T = TypeVar("T", bound="SandboxForkResponse")


@_attrs_define
class SandboxForkResponse:
    """Response returned after forking a sandbox. Contains either the new sandbox or application depending on the fork
    type.

        Attributes:
            name (str | Unset): Name of the created or updated resource
            snapshot_id (str | Unset): The snapshot ID the fork was created from. Set only when the fork went through a
                snapshot, meaning an explicit snapshotId was supplied or the fork target is an application. Empty when the fork
                copied the source sandbox's live state directly.
            type_ (SandboxForkResponseType | Unset): Type of resource that was created (sandbox or application)
            url (str | Unset): Auto-generated endpoint URL for accessing the created or updated resource.
    """

    name: str | Unset = UNSET
    snapshot_id: str | Unset = UNSET
    type_: SandboxForkResponseType | Unset = UNSET
    url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        snapshot_id = self.snapshot_id

        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

        url = self.url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if snapshot_id is not UNSET:
            field_dict["snapshotId"] = snapshot_id
        if type_ is not UNSET:
            field_dict["type"] = type_
        if url is not UNSET:
            field_dict["url"] = url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name", UNSET)

        snapshot_id = d.pop("snapshotId", d.pop("snapshot_id", UNSET))

        _type_ = d.pop("type", d.pop("type_", UNSET))
        type_: SandboxForkResponseType | Unset
        if isinstance(_type_, Unset) or _type_ == "":
            type_ = UNSET
        else:
            type_ = SandboxForkResponseType(_type_)

        url = d.pop("url", UNSET)

        sandbox_fork_response = cls(
            name=name,
            snapshot_id=snapshot_id,
            type_=type_,
            url=url,
        )

        sandbox_fork_response.additional_properties = d
        return sandbox_fork_response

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
