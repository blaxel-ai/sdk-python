from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.github_runner_duration_bucket_label import GithubRunnerDurationBucketLabel

T = TypeVar("T", bound="GithubRunnerDurationBucket")


@_attrs_define
class GithubRunnerDurationBucket:
    """Number of GitHub runner jobs whose duration falls in a range.

    Attributes:
        count (int): Number of jobs.
        label (GithubRunnerDurationBucketLabel): The duration range.
    """

    count: int
    label: GithubRunnerDurationBucketLabel
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        count = self.count

        label = self.label.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "count": count,
                "label": label,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        count = d.pop("count")

        label = GithubRunnerDurationBucketLabel(d.pop("label"))

        github_runner_duration_bucket = cls(
            count=count,
            label=label,
        )

        github_runner_duration_bucket.additional_properties = d
        return github_runner_duration_bucket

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
