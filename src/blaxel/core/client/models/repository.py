from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Repository")


@_attrs_define
class Repository:
    """Repository

    Attributes:
        linked_by (str | Unset): User who linked this GitHub repository. Set by the server once it has checked that this
            user can reach the repository through the Blaxel GitHub App; pushes to the repository only deploy an agent whose
            link has one. Any value sent by a client is ignored.
        type_ (str | Unset): Repository type Example: github.
        url (str | Unset): Repository URL Example: https://github.com/my-org/my-agent.
    """

    linked_by: str | Unset = UNSET
    type_: str | Unset = UNSET
    url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        linked_by = self.linked_by

        type_ = self.type_

        url = self.url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if linked_by is not UNSET:
            field_dict["linkedBy"] = linked_by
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
        linked_by = d.pop("linkedBy", d.pop("linked_by", UNSET))

        type_ = d.pop("type", d.pop("type_", UNSET))

        url = d.pop("url", UNSET)

        repository = cls(
            linked_by=linked_by,
            type_=type_,
            url=url,
        )

        repository.additional_properties = d
        return repository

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
