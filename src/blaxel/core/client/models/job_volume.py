from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.job_volume_type import JobVolumeType
from ..types import UNSET, Unset

T = TypeVar("T", bound="JobVolume")


@_attrs_define
class JobVolume:
    """Ephemeral volume for a job. Temporary disk-backed storage that is created when the job starts and destroyed when it
    completes.

        Attributes:
            mount_path (str): Absolute filesystem path where the volume will be mounted inside the container Example:
                /mnt/data.
            name (str): Identifier for the volume, used to reference it internally Example: scratch.
            size_mb (int): Storage capacity in megabytes Example: 102400.
            type_ (JobVolumeType): Type of volume. Currently only "ephemeral" is supported. Example: ephemeral.
            read_only (bool | Unset): If true, the volume is mounted read-only Example: False.
    """

    mount_path: str
    name: str
    size_mb: int
    type_: JobVolumeType
    read_only: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        mount_path = self.mount_path

        name = self.name

        size_mb = self.size_mb

        type_: Any = UNSET
        if self.type_ is not None and not isinstance(self.type_, Unset):
            type_ = self.type_.value

        read_only = self.read_only

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if mount_path is not UNSET:
            field_dict["mountPath"] = mount_path
        if name is not UNSET:
            field_dict["name"] = name
        if size_mb is not UNSET:
            field_dict["sizeMb"] = size_mb
        if type_ is not UNSET:
            field_dict["type"] = type_
        if read_only is not UNSET:
            field_dict["readOnly"] = read_only

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        mount_path = d.pop("mountPath", d.pop("mount_path", UNSET))

        name = d.pop("name", UNSET)

        size_mb = d.pop("sizeMb", d.pop("size_mb", UNSET))

        _type_ = d.pop("type", d.pop("type_", UNSET))
        type_: JobVolumeType | Unset
        if isinstance(_type_, Unset) or _type_ == "":
            type_ = UNSET
        else:
            type_ = JobVolumeType(_type_)

        read_only = d.pop("readOnly", d.pop("read_only", UNSET))

        job_volume = cls(
            mount_path=mount_path,
            name=name,
            size_mb=size_mb,
            type_=type_,
            read_only=read_only,
        )

        job_volume.additional_properties = d
        return job_volume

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
