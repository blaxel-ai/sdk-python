from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GithubRunnerSlowJob")


@_attrs_define
class GithubRunnerSlowJob:
    """A job of a workflow, with its average duration over an analytics window.

    Attributes:
        average_duration_seconds (float): Average seconds from the job's start to its completion.
        job_name (str): Name of the job in the workflow.
        repository (str): Repository, as owner/name.
        runs (int): Completed runs of the job that started.
        workflow_name (str): Name of the workflow.
    """

    average_duration_seconds: float
    job_name: str
    repository: str
    runs: int
    workflow_name: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        average_duration_seconds = self.average_duration_seconds

        job_name = self.job_name

        repository = self.repository

        runs = self.runs

        workflow_name = self.workflow_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "averageDurationSeconds": average_duration_seconds,
                "jobName": job_name,
                "repository": repository,
                "runs": runs,
                "workflowName": workflow_name,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        average_duration_seconds = (
            d.pop("averageDurationSeconds")
            if "averageDurationSeconds" in d
            else d.pop("average_duration_seconds")
        )

        job_name = d.pop("jobName") if "jobName" in d else d.pop("job_name")

        repository = d.pop("repository")

        runs = d.pop("runs")

        workflow_name = d.pop("workflowName") if "workflowName" in d else d.pop("workflow_name")

        github_runner_slow_job = cls(
            average_duration_seconds=average_duration_seconds,
            job_name=job_name,
            repository=repository,
            runs=runs,
            workflow_name=workflow_name,
        )

        github_runner_slow_job.additional_properties = d
        return github_runner_slow_job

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
