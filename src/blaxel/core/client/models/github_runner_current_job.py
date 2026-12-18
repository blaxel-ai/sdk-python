from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GithubRunnerCurrentJob")


@_attrs_define
class GithubRunnerCurrentJob:
    """The GitHub job a runner sandbox is running or about to run.

    Attributes:
        id (str): ID of the job on GitHub.
        job_name (str): Name of the job in the workflow.
        workflow_name (str): Name of the workflow.
        started_at (str | Unset): When the runner picked the job up.
    """

    id: str
    job_name: str
    workflow_name: str
    started_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        job_name = self.job_name

        workflow_name = self.workflow_name

        started_at = self.started_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "jobName": job_name,
                "workflowName": workflow_name,
            }
        )
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        id = d.pop("id")

        job_name = d.pop("jobName") if "jobName" in d else d.pop("job_name")

        workflow_name = d.pop("workflowName") if "workflowName" in d else d.pop("workflow_name")

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        github_runner_current_job = cls(
            id=id,
            job_name=job_name,
            workflow_name=workflow_name,
            started_at=started_at,
        )

        github_runner_current_job.additional_properties = d
        return github_runner_current_job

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
