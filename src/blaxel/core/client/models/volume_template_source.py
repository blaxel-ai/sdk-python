from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.volume_template_source_file import VolumeTemplateSourceFile


T = TypeVar("T", bound="VolumeTemplateSource")


@_attrs_define
class VolumeTemplateSource:
    """What a volume template is built from, on the hosts that run its sandboxes. A host that does not have the template
    yet downloads the archives and unpacks them into the template's volume, then runs the command in a build VM with
    that volume mounted at the sandbox's mount path, and keeps the result. Each distinct source is a version of the
    template.

        Attributes:
            command (list[str]): Command of the build VM, run once the archives are unpacked. It finishes the volume and
                exits 0. Example: ["sh", "-c", "chown -R 1000:1000 /data"].
            image (str): Image of the build VM Example: blaxel/base-image:latest.
            size (int): Size of the template's filesystem in MB Example: 10240.
            files (list[VolumeTemplateSourceFile] | Unset): Archives the host downloads and unpacks into the root of the
                template's volume before the build VM starts (at most 4096)
    """

    command: list[str]
    image: str
    size: int
    files: list[VolumeTemplateSourceFile] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        command = self.command

        image = self.image

        size = self.size

        files: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.files, Unset):
            files = []
            for files_item_data in self.files:
                if type(files_item_data) is dict:
                    files_item = files_item_data
                else:
                    files_item = files_item_data.to_dict()
                files.append(files_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "command": command,
                "image": image,
                "size": size,
            }
        )
        if files is not UNSET:
            field_dict["files"] = files

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.volume_template_source_file import VolumeTemplateSourceFile  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        command = cast(list[str], d.pop("command"))

        image = d.pop("image")

        size = d.pop("size")

        files = []
        _files = d.pop("files", UNSET)
        for files_item_data in _files or []:
            files_item = VolumeTemplateSourceFile.from_dict(files_item_data)

            files.append(files_item)

        volume_template_source = cls(
            command=command,
            image=image,
            size=size,
            files=files,
        )

        volume_template_source.additional_properties = d
        return volume_template_source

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
