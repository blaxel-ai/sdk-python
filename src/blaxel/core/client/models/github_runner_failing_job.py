from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GithubRunnerFailingJob")


@_attrs_define
class GithubRunnerFailingJob:
    """A job of a workflow, with how often its runs failed over an analytics window.

    Attributes:
        failed (int): Runs that failed, timed out or failed to start.
        failure_rate (float): Failed runs over finished runs, from 0 to 1.
        finished (int): Runs that succeeded or failed. Cancelled runs are left out.
        job_name (str): Name of the job in the workflow.
        repository (str): Repository, as owner/name.
        workflow_name (str): Name of the workflow.
    """

    failed: int
    failure_rate: float
    finished: int
    job_name: str
    repository: str
    workflow_name: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        failed = self.failed

        failure_rate = self.failure_rate

        finished = self.finished

        job_name = self.job_name

        repository = self.repository

        workflow_name = self.workflow_name

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "failed": failed,
                "failureRate": failure_rate,
                "finished": finished,
                "jobName": job_name,
                "repository": repository,
                "workflowName": workflow_name,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        failed = d.pop("failed")

        failure_rate = d.pop("failureRate") if "failureRate" in d else d.pop("failure_rate")

        finished = d.pop("finished")

        job_name = d.pop("jobName") if "jobName" in d else d.pop("job_name")

        repository = d.pop("repository")

        workflow_name = d.pop("workflowName") if "workflowName" in d else d.pop("workflow_name")

        github_runner_failing_job = cls(
            failed=failed,
            failure_rate=failure_rate,
            finished=finished,
            job_name=job_name,
            repository=repository,
            workflow_name=workflow_name,
        )

        github_runner_failing_job.additional_properties = d
        return github_runner_failing_job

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
