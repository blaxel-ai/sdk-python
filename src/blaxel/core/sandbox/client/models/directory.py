from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.file import File
    from ..models.subdirectory import Subdirectory


T = TypeVar("T", bound="Directory")


@_attrs_define
class Directory:
    """
    Attributes:
        files (list[File]):
        name (str):
        path (str):
        subdirectories (list[Subdirectory]): @name Subdirectories
        recursive (bool | Unset): Recursive is true when files and subdirectories hold every level below
            path (tree read with recursive=true). Older APIs ignore that parameter
            and omit this field, so clients can tell a one-level listing apart.
    """

    files: list[File]
    name: str
    path: str
    subdirectories: list[Subdirectory]
    recursive: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        files: Any = UNSET
        if self.files is not None and not isinstance(self.files, Unset):
            files = []
            for files_item_data in self.files:
                if type(files_item_data) is dict:
                    files_item = files_item_data
                else:
                    files_item = files_item_data.to_dict()
                files.append(files_item)

        name = self.name

        path = self.path

        subdirectories: Any = UNSET
        if self.subdirectories is not None and not isinstance(self.subdirectories, Unset):
            subdirectories = []
            for subdirectories_item_data in self.subdirectories:
                if type(subdirectories_item_data) is dict:
                    subdirectories_item = subdirectories_item_data
                else:
                    subdirectories_item = subdirectories_item_data.to_dict()
                subdirectories.append(subdirectories_item)

        recursive = self.recursive

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if files is not UNSET:
            field_dict["files"] = files
        if name is not UNSET:
            field_dict["name"] = name
        if path is not UNSET:
            field_dict["path"] = path
        if subdirectories is not UNSET:
            field_dict["subdirectories"] = subdirectories
        if recursive is not UNSET:
            field_dict["recursive"] = recursive

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.file import File  # noqa: PLC0415
        from ..models.subdirectory import Subdirectory  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        files = []
        _files = d.pop("files", UNSET)
        for files_item_data in _files or []:
            files_item = File.from_dict(files_item_data)

            files.append(files_item)

        name = d.pop("name", UNSET)

        path = d.pop("path", UNSET)

        subdirectories = []
        _subdirectories = d.pop("subdirectories", UNSET)
        for subdirectories_item_data in _subdirectories or []:
            subdirectories_item = Subdirectory.from_dict(subdirectories_item_data)

            subdirectories.append(subdirectories_item)

        recursive = d.pop("recursive", UNSET)

        directory = cls(
            files=files,
            name=name,
            path=path,
            subdirectories=subdirectories,
            recursive=recursive,
        )

        directory.additional_properties = d
        return directory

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
