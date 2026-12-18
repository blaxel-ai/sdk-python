from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.github_runner_run_conclusion import GithubRunnerRunConclusion
from ..models.github_runner_run_status import GithubRunnerRunStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_job import GithubRunnerJob


T = TypeVar("T", bound="GithubRunnerRun")


@_attrs_define
class GithubRunnerRun:
    """An attempt of a GitHub Actions workflow run and its jobs that asked for a Blaxel runner. Its status, conclusion and
    times come from those jobs only.

        Attributes:
            head_branch (str): Branch the run is for. Example: main.
            head_sha (str): Commit the run is for.
            html_url (str): The run attempt on GitHub.
            id (str): The run attempt, as repository/runId/runAttempt. Example: my-org/api/12345678901/1.
            jobs (list[GithubRunnerJob]): The run's jobs that asked for a Blaxel runner, in the order GitHub queued them,
                without their steps.
            repository (str): Repository of the run, as owner/name. Example: my-org/api.
            run_attempt (int): Attempt of the workflow run, from 1. Example: 1.
            run_id (str): ID of the workflow run on GitHub. Example: 12345678901.
            runner_minutes (float): Minutes the run's jobs ran on Blaxel runners, from each job's start to its completion.
            status (GithubRunnerRunStatus): in_progress while any of its jobs runs or some finished and others wait, queued
                while all wait, completed once all finished.
            workflow_name (str): Name of the workflow. Example: CI.
            completed_at (str | Unset): When the run's last job completed. Set only on a completed run.
            conclusion (GithubRunnerRunConclusion | Unset): Result of a completed run, from its jobs. failure when any
                failed, timed out or failed to start, then cancelled, then action_required, skipped when none ran, otherwise
                success.
            duration_seconds (float | Unset): Seconds from queuedAt to completedAt. Set only on a completed run.
            queued_at (str | Unset): When GitHub queued the run's first job.
            started_at (str | Unset): When a runner picked the run's first job up.
    """

    head_branch: str
    head_sha: str
    html_url: str
    id: str
    jobs: list[GithubRunnerJob]
    repository: str
    run_attempt: int
    run_id: str
    runner_minutes: float
    status: GithubRunnerRunStatus
    workflow_name: str
    completed_at: str | Unset = UNSET
    conclusion: GithubRunnerRunConclusion | Unset = UNSET
    duration_seconds: float | Unset = UNSET
    queued_at: str | Unset = UNSET
    started_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        head_branch = self.head_branch

        head_sha = self.head_sha

        html_url = self.html_url

        id = self.id

        jobs = []
        for jobs_item_data in self.jobs:
            if type(jobs_item_data) is dict:
                jobs_item = jobs_item_data
            else:
                jobs_item = jobs_item_data.to_dict()
            jobs.append(jobs_item)

        repository = self.repository

        run_attempt = self.run_attempt

        run_id = self.run_id

        runner_minutes = self.runner_minutes

        status = self.status.value

        workflow_name = self.workflow_name

        completed_at = self.completed_at

        conclusion: str | Unset = UNSET
        if not isinstance(self.conclusion, Unset):
            conclusion = self.conclusion.value

        duration_seconds = self.duration_seconds

        queued_at = self.queued_at

        started_at = self.started_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "headBranch": head_branch,
                "headSha": head_sha,
                "htmlUrl": html_url,
                "id": id,
                "jobs": jobs,
                "repository": repository,
                "runAttempt": run_attempt,
                "runId": run_id,
                "runnerMinutes": runner_minutes,
                "status": status,
                "workflowName": workflow_name,
            }
        )
        if completed_at is not UNSET:
            field_dict["completedAt"] = completed_at
        if conclusion is not UNSET:
            field_dict["conclusion"] = conclusion
        if duration_seconds is not UNSET:
            field_dict["durationSeconds"] = duration_seconds
        if queued_at is not UNSET:
            field_dict["queuedAt"] = queued_at
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_job import GithubRunnerJob  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        head_branch = d.pop("headBranch") if "headBranch" in d else d.pop("head_branch")

        head_sha = d.pop("headSha") if "headSha" in d else d.pop("head_sha")

        html_url = d.pop("htmlUrl") if "htmlUrl" in d else d.pop("html_url")

        id = d.pop("id")

        jobs = []
        _jobs = d.pop("jobs")
        for jobs_item_data in _jobs:
            jobs_item = GithubRunnerJob.from_dict(jobs_item_data)

            jobs.append(jobs_item)

        repository = d.pop("repository")

        run_attempt = d.pop("runAttempt") if "runAttempt" in d else d.pop("run_attempt")

        run_id = d.pop("runId") if "runId" in d else d.pop("run_id")

        runner_minutes = d.pop("runnerMinutes") if "runnerMinutes" in d else d.pop("runner_minutes")

        status = GithubRunnerRunStatus(d.pop("status"))

        workflow_name = d.pop("workflowName") if "workflowName" in d else d.pop("workflow_name")

        completed_at = d.pop("completedAt", d.pop("completed_at", UNSET))

        _conclusion = d.pop("conclusion", UNSET)
        conclusion: GithubRunnerRunConclusion | Unset
        if isinstance(_conclusion, Unset) or _conclusion == "":
            conclusion = UNSET
        else:
            conclusion = GithubRunnerRunConclusion(_conclusion)

        duration_seconds = d.pop("durationSeconds", d.pop("duration_seconds", UNSET))

        queued_at = d.pop("queuedAt", d.pop("queued_at", UNSET))

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        github_runner_run = cls(
            head_branch=head_branch,
            head_sha=head_sha,
            html_url=html_url,
            id=id,
            jobs=jobs,
            repository=repository,
            run_attempt=run_attempt,
            run_id=run_id,
            runner_minutes=runner_minutes,
            status=status,
            workflow_name=workflow_name,
            completed_at=completed_at,
            conclusion=conclusion,
            duration_seconds=duration_seconds,
            queued_at=queued_at,
            started_at=started_at,
        )

        github_runner_run.additional_properties = d
        return github_runner_run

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
