from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CopyRequest")


@_attrs_define
class CopyRequest:
    """
    Attributes:
        destination (str):  Example: /app/destination.
        source (str):  Example: /app/source.
        no_overwrite (bool | Unset):  Default: False. Example: False.
    """

    destination: str
    source: str
    no_overwrite: bool | Unset = False
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        destination = self.destination

        source = self.source

        no_overwrite = self.no_overwrite

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if destination is not UNSET:
            field_dict["destination"] = destination
        if source is not UNSET:
            field_dict["source"] = source
        if no_overwrite is not UNSET:
            field_dict["noOverwrite"] = no_overwrite

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        destination = d.pop("destination", UNSET)

        source = d.pop("source", UNSET)

        no_overwrite = d.pop("noOverwrite", d.pop("no_overwrite", UNSET))

        copy_request = cls(
            destination=destination,
            source=source,
            no_overwrite=no_overwrite,
        )

        copy_request.additional_properties = d
        return copy_request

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
