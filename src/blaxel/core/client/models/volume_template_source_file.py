from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.volume_template_source_file_extract import VolumeTemplateSourceFileExtract

T = TypeVar("T", bound="VolumeTemplateSourceFile")


@_attrs_define
class VolumeTemplateSourceFile:
    """An archive a volume template's build downloads and unpacks

    Attributes:
        extract (VolumeTemplateSourceFileExtract): Format of the archive
        name (str): Name of the archive, relative and unique in the source; it names the archive in build errors
            Example: snapshot.tar.zst.
        size (int): Size of the archive in bytes
        url (str): https URL the host downloads the archive from
    """

    extract: VolumeTemplateSourceFileExtract
    name: str
    size: int
    url: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        extract = self.extract.value

        name = self.name

        size = self.size

        url = self.url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "extract": extract,
                "name": name,
                "size": size,
                "url": url,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        extract = VolumeTemplateSourceFileExtract(d.pop("extract"))

        name = d.pop("name")

        size = d.pop("size")

        url = d.pop("url")

        volume_template_source_file = cls(
            extract=extract,
            name=name,
            size=size,
            url=url,
        )

        volume_template_source_file.additional_properties = d
        return volume_template_source_file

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
