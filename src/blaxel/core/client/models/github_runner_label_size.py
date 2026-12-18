from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GithubRunnerLabelSize")


@_attrs_define
class GithubRunnerLabelSize:
    """A size of the Blaxel runner labels, as in blaxel-4 or blaxel-ci-4, and what a runner of that size gets.

    Attributes:
        memory_mb (int): Memory in MB a runner sandbox of this size gets. Example: 16384.
        size (int): The size in the label. Example: 4.
        vcpu (int): vCPUs a runner sandbox of this size gets. Example: 6.
    """

    memory_mb: int
    size: int
    vcpu: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        memory_mb = self.memory_mb

        size = self.size

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "memoryMb": memory_mb,
                "size": size,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        memory_mb = d.pop("memoryMb") if "memoryMb" in d else d.pop("memory_mb")

        size = d.pop("size")

        vcpu = d.pop("vcpu")

        github_runner_label_size = cls(
            memory_mb=memory_mb,
            size=size,
            vcpu=vcpu,
        )

        github_runner_label_size.additional_properties = d
        return github_runner_label_size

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
