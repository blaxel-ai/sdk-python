from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GithubRunnerJobStep")


@_attrs_define
class GithubRunnerJobStep:
    """A step of a GitHub Actions job.

    Attributes:
        name (str): Name of the step.
        number (int): Position of the step in the job.
        status (str): Status of the step on GitHub.
        completed_at (str | Unset): When the step completed.
        conclusion (str | Unset): Result of a completed step.
        started_at (str | Unset): When the step started.
    """

    name: str
    number: int
    status: str
    completed_at: str | Unset = UNSET
    conclusion: str | Unset = UNSET
    started_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        number = self.number

        status = self.status

        completed_at = self.completed_at

        conclusion = self.conclusion

        started_at = self.started_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "number": number,
                "status": status,
            }
        )
        if completed_at is not UNSET:
            field_dict["completedAt"] = completed_at
        if conclusion is not UNSET:
            field_dict["conclusion"] = conclusion
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name")

        number = d.pop("number")

        status = d.pop("status")

        completed_at = d.pop("completedAt", d.pop("completed_at", UNSET))

        conclusion = d.pop("conclusion", UNSET)

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        github_runner_job_step = cls(
            name=name,
            number=number,
            status=status,
            completed_at=completed_at,
            conclusion=conclusion,
            started_at=started_at,
        )

        github_runner_job_step.additional_properties = d
        return github_runner_job_step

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
