from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="DriveMountRequest")


@_attrs_define
class DriveMountRequest:
    """
    Attributes:
        drive_name (str):
        mount_path (str):
        drive_path (str | Unset): Optional, defaults to "/"
        gid_map (str | Unset): Optional, local GID to map (filer GID is always 0)
        read_only (bool | Unset): Optional, defaults to false
        uid_map (str | Unset): Optional, local UID to map (filer UID is always 0)
    """

    drive_name: str
    mount_path: str
    drive_path: str | Unset = UNSET
    gid_map: str | Unset = UNSET
    read_only: bool | Unset = UNSET
    uid_map: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        drive_name = self.drive_name

        mount_path = self.mount_path

        drive_path = self.drive_path

        gid_map = self.gid_map

        read_only = self.read_only

        uid_map = self.uid_map

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if drive_name is not UNSET:
            field_dict["driveName"] = drive_name
        if mount_path is not UNSET:
            field_dict["mountPath"] = mount_path
        if drive_path is not UNSET:
            field_dict["drivePath"] = drive_path
        if gid_map is not UNSET:
            field_dict["gidMap"] = gid_map
        if read_only is not UNSET:
            field_dict["readOnly"] = read_only
        if uid_map is not UNSET:
            field_dict["uidMap"] = uid_map

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        drive_name = d.pop("driveName", d.pop("drive_name", UNSET))

        mount_path = d.pop("mountPath", d.pop("mount_path", UNSET))

        drive_path = d.pop("drivePath", d.pop("drive_path", UNSET))

        gid_map = d.pop("gidMap", d.pop("gid_map", UNSET))

        read_only = d.pop("readOnly", d.pop("read_only", UNSET))

        uid_map = d.pop("uidMap", d.pop("uid_map", UNSET))

        drive_mount_request = cls(
            drive_name=drive_name,
            mount_path=mount_path,
            drive_path=drive_path,
            gid_map=gid_map,
            read_only=read_only,
            uid_map=uid_map,
        )

        drive_mount_request.additional_properties = d
        return drive_mount_request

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
