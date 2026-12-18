from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.github_runner_job_status import GithubRunnerJobStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_job_start_attempt import GithubRunnerJobStartAttempt
    from ..models.github_runner_job_step import GithubRunnerJobStep


T = TypeVar("T", bound="GithubRunnerJob")


@_attrs_define
class GithubRunnerJob:
    """A GitHub Actions workflow job whose runs-on label asked for a Blaxel runner, as recorded from GitHub's events and
    from Blaxel's attempts to start a runner for it. Jobs are kept 30 days.

        Attributes:
            head_branch (str): Branch the workflow run is for. Example: main.
            head_sha (str): Commit the workflow run is for.
            html_url (str): The job on GitHub.
            id (str): ID of the job on GitHub. Example: 41234567890.
            job_name (str): Name of the job in the workflow. Example: build.
            label (str): The runs-on label that asked for a Blaxel runner. Example: blaxel-ci-2.
            repository (str): Repository of the job, as owner/name. Example: my-org/my-repo.
            run_attempt (int): Attempt of the workflow run, 1 for the first run and higher for re-runs. Example: 1.
            run_id (str): ID of the workflow run on GitHub. Example: 12345678901.
            runner (str): Runner named by the label, default for a plain blaxel label. Example: ci.
            status (GithubRunnerJobStatus): Status of the job on GitHub.
            vcpu (int): vCPUs of the runner sandbox, from the label. Example: 2.
            workflow_name (str): Name of the workflow. Example: CI.
            completed_at (str | Unset): When the job completed, as GitHub reports it.
            conclusion (str | Unset): Result of a completed job, as GitHub reports it. Example: success.
            duration_seconds (float | Unset): Seconds from startedAt to completedAt.
            oom_kills (int | Unset): Processes the kernel killed for running out of memory on the job's runner sandbox while
                the job ran. Set only when above 0. Example: 1.
            queue_seconds (float | Unset): Seconds from queuedAt to startedAt.
            queued_at (str | Unset): When GitHub queued the job.
            received_at (str | Unset): When Blaxel first received the job.
            runner_name (str | Unset): Name of the GitHub runner that picked the job up.
            runner_started_at (str | Unset): When the runner process started in the sandbox, at the latest attempt to start
                a runner.
            sandbox (str | Unset): Name of the runner sandbox in the workspace that Blaxel started for the job.
            sandbox_memory_mb (int | Unset): Memory in MB the job's runner sandbox gets, read the same way as sandboxVcpu.
                Example: 16384.
            sandbox_ready_at (str | Unset): When the runner sandbox answered, at the latest attempt to start a runner.
            sandbox_vcpu (int | Unset): vCPUs the job's runner sandbox gets. On a single job read, from the sandbox the job
                ran on while it exists; otherwise what the platform gives a sandbox of the label's size in this workspace.
                Example: 6.
            skip_condition (str | Unset): The job's if condition that did not hold, when that is why a skipped job did not
                run, without its ${{ }} wrapper and with its whitespace collapsed. At most 300 characters. Example:
                github.event_name == 'push'.
            skip_needs (list[str] | Unset): Names of the jobs a skipped job needs, when it was skipped because one of them
                did not succeed and it has no if condition of its own. At most 10. Not set together with skipPaths or
                skipCondition.
            skip_paths (list[str] | Unset): Path patterns of the workflow's paths filter that matched no changed file, when
                that is why a skipped job did not run. At most 10. Not set together with skipCondition, and neither is set when
                the reason is unknown.
            start_attempts (list[GithubRunnerJobStartAttempt] | Unset): Attempts to start a runner for the job, oldest
                first, the first 10 kept. Only returned when a single job is read.
            start_error (str | Unset): Why Blaxel could not start a runner for the job at its latest attempt. Empty when the
                runner started.
            start_retrying (bool | Unset): True when the latest attempt to start a runner failed and GitHub still has the
                job queued. Blaxel keeps trying until a runner picks the job up or GitHub finishes it. False for a refusal that
                retrying cannot change, such as a run from a fork.
            started_at (str | Unset): When a runner picked the job up, as GitHub reports it.
            steps (list[GithubRunnerJobStep] | Unset): Steps of the job, as GitHub last reported them, at most 100. Only
                returned when a single job is read.
    """

    head_branch: str
    head_sha: str
    html_url: str
    id: str
    job_name: str
    label: str
    repository: str
    run_attempt: int
    run_id: str
    runner: str
    status: GithubRunnerJobStatus
    vcpu: int
    workflow_name: str
    completed_at: str | Unset = UNSET
    conclusion: str | Unset = UNSET
    duration_seconds: float | Unset = UNSET
    oom_kills: int | Unset = UNSET
    queue_seconds: float | Unset = UNSET
    queued_at: str | Unset = UNSET
    received_at: str | Unset = UNSET
    runner_name: str | Unset = UNSET
    runner_started_at: str | Unset = UNSET
    sandbox: str | Unset = UNSET
    sandbox_memory_mb: int | Unset = UNSET
    sandbox_ready_at: str | Unset = UNSET
    sandbox_vcpu: int | Unset = UNSET
    skip_condition: str | Unset = UNSET
    skip_needs: list[str] | Unset = UNSET
    skip_paths: list[str] | Unset = UNSET
    start_attempts: list[GithubRunnerJobStartAttempt] | Unset = UNSET
    start_error: str | Unset = UNSET
    start_retrying: bool | Unset = UNSET
    started_at: str | Unset = UNSET
    steps: list[GithubRunnerJobStep] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        head_branch = self.head_branch

        head_sha = self.head_sha

        html_url = self.html_url

        id = self.id

        job_name = self.job_name

        label = self.label

        repository = self.repository

        run_attempt = self.run_attempt

        run_id = self.run_id

        runner = self.runner

        status = self.status.value

        vcpu = self.vcpu

        workflow_name = self.workflow_name

        completed_at = self.completed_at

        conclusion = self.conclusion

        duration_seconds = self.duration_seconds

        oom_kills = self.oom_kills

        queue_seconds = self.queue_seconds

        queued_at = self.queued_at

        received_at = self.received_at

        runner_name = self.runner_name

        runner_started_at = self.runner_started_at

        sandbox = self.sandbox

        sandbox_memory_mb = self.sandbox_memory_mb

        sandbox_ready_at = self.sandbox_ready_at

        sandbox_vcpu = self.sandbox_vcpu

        skip_condition = self.skip_condition

        skip_needs: list[str] | Unset = UNSET
        if not isinstance(self.skip_needs, Unset):
            skip_needs = self.skip_needs

        skip_paths: list[str] | Unset = UNSET
        if not isinstance(self.skip_paths, Unset):
            skip_paths = self.skip_paths

        start_attempts: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.start_attempts, Unset):
            start_attempts = []
            for start_attempts_item_data in self.start_attempts:
                if type(start_attempts_item_data) is dict:
                    start_attempts_item = start_attempts_item_data
                else:
                    start_attempts_item = start_attempts_item_data.to_dict()
                start_attempts.append(start_attempts_item)

        start_error = self.start_error

        start_retrying = self.start_retrying

        started_at = self.started_at

        steps: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.steps, Unset):
            steps = []
            for steps_item_data in self.steps:
                if type(steps_item_data) is dict:
                    steps_item = steps_item_data
                else:
                    steps_item = steps_item_data.to_dict()
                steps.append(steps_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "headBranch": head_branch,
                "headSha": head_sha,
                "htmlUrl": html_url,
                "id": id,
                "jobName": job_name,
                "label": label,
                "repository": repository,
                "runAttempt": run_attempt,
                "runId": run_id,
                "runner": runner,
                "status": status,
                "vcpu": vcpu,
                "workflowName": workflow_name,
            }
        )
        if completed_at is not UNSET:
            field_dict["completedAt"] = completed_at
        if conclusion is not UNSET:
            field_dict["conclusion"] = conclusion
        if duration_seconds is not UNSET:
            field_dict["durationSeconds"] = duration_seconds
        if oom_kills is not UNSET:
            field_dict["oomKills"] = oom_kills
        if queue_seconds is not UNSET:
            field_dict["queueSeconds"] = queue_seconds
        if queued_at is not UNSET:
            field_dict["queuedAt"] = queued_at
        if received_at is not UNSET:
            field_dict["receivedAt"] = received_at
        if runner_name is not UNSET:
            field_dict["runnerName"] = runner_name
        if runner_started_at is not UNSET:
            field_dict["runnerStartedAt"] = runner_started_at
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox
        if sandbox_memory_mb is not UNSET:
            field_dict["sandboxMemoryMb"] = sandbox_memory_mb
        if sandbox_ready_at is not UNSET:
            field_dict["sandboxReadyAt"] = sandbox_ready_at
        if sandbox_vcpu is not UNSET:
            field_dict["sandboxVcpu"] = sandbox_vcpu
        if skip_condition is not UNSET:
            field_dict["skipCondition"] = skip_condition
        if skip_needs is not UNSET:
            field_dict["skipNeeds"] = skip_needs
        if skip_paths is not UNSET:
            field_dict["skipPaths"] = skip_paths
        if start_attempts is not UNSET:
            field_dict["startAttempts"] = start_attempts
        if start_error is not UNSET:
            field_dict["startError"] = start_error
        if start_retrying is not UNSET:
            field_dict["startRetrying"] = start_retrying
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at
        if steps is not UNSET:
            field_dict["steps"] = steps

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_job_start_attempt import GithubRunnerJobStartAttempt  # noqa: PLC0415
        from ..models.github_runner_job_step import GithubRunnerJobStep  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        head_branch = d.pop("headBranch") if "headBranch" in d else d.pop("head_branch")

        head_sha = d.pop("headSha") if "headSha" in d else d.pop("head_sha")

        html_url = d.pop("htmlUrl") if "htmlUrl" in d else d.pop("html_url")

        id = d.pop("id")

        job_name = d.pop("jobName") if "jobName" in d else d.pop("job_name")

        label = d.pop("label")

        repository = d.pop("repository")

        run_attempt = d.pop("runAttempt") if "runAttempt" in d else d.pop("run_attempt")

        run_id = d.pop("runId") if "runId" in d else d.pop("run_id")

        runner = d.pop("runner")

        status = GithubRunnerJobStatus(d.pop("status"))

        vcpu = d.pop("vcpu")

        workflow_name = d.pop("workflowName") if "workflowName" in d else d.pop("workflow_name")

        completed_at = d.pop("completedAt", d.pop("completed_at", UNSET))

        conclusion = d.pop("conclusion", UNSET)

        duration_seconds = d.pop("durationSeconds", d.pop("duration_seconds", UNSET))

        oom_kills = d.pop("oomKills", d.pop("oom_kills", UNSET))

        queue_seconds = d.pop("queueSeconds", d.pop("queue_seconds", UNSET))

        queued_at = d.pop("queuedAt", d.pop("queued_at", UNSET))

        received_at = d.pop("receivedAt", d.pop("received_at", UNSET))

        runner_name = d.pop("runnerName", d.pop("runner_name", UNSET))

        runner_started_at = d.pop("runnerStartedAt", d.pop("runner_started_at", UNSET))

        sandbox = d.pop("sandbox", UNSET)

        sandbox_memory_mb = d.pop("sandboxMemoryMb", d.pop("sandbox_memory_mb", UNSET))

        sandbox_ready_at = d.pop("sandboxReadyAt", d.pop("sandbox_ready_at", UNSET))

        sandbox_vcpu = d.pop("sandboxVcpu", d.pop("sandbox_vcpu", UNSET))

        skip_condition = d.pop("skipCondition", d.pop("skip_condition", UNSET))

        skip_needs = cast(list[str], d.pop("skipNeeds", d.pop("skip_needs", UNSET)))

        skip_paths = cast(list[str], d.pop("skipPaths", d.pop("skip_paths", UNSET)))

        start_attempts = []
        _start_attempts = d.pop("startAttempts", d.pop("start_attempts", UNSET))
        for start_attempts_item_data in _start_attempts or []:
            start_attempts_item = GithubRunnerJobStartAttempt.from_dict(start_attempts_item_data)

            start_attempts.append(start_attempts_item)

        start_error = d.pop("startError", d.pop("start_error", UNSET))

        start_retrying = d.pop("startRetrying", d.pop("start_retrying", UNSET))

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        steps = []
        _steps = d.pop("steps", UNSET)
        for steps_item_data in _steps or []:
            steps_item = GithubRunnerJobStep.from_dict(steps_item_data)

            steps.append(steps_item)

        github_runner_job = cls(
            head_branch=head_branch,
            head_sha=head_sha,
            html_url=html_url,
            id=id,
            job_name=job_name,
            label=label,
            repository=repository,
            run_attempt=run_attempt,
            run_id=run_id,
            runner=runner,
            status=status,
            vcpu=vcpu,
            workflow_name=workflow_name,
            completed_at=completed_at,
            conclusion=conclusion,
            duration_seconds=duration_seconds,
            oom_kills=oom_kills,
            queue_seconds=queue_seconds,
            queued_at=queued_at,
            received_at=received_at,
            runner_name=runner_name,
            runner_started_at=runner_started_at,
            sandbox=sandbox,
            sandbox_memory_mb=sandbox_memory_mb,
            sandbox_ready_at=sandbox_ready_at,
            sandbox_vcpu=sandbox_vcpu,
            skip_condition=skip_condition,
            skip_needs=skip_needs,
            skip_paths=skip_paths,
            start_attempts=start_attempts,
            start_error=start_error,
            start_retrying=start_retrying,
            started_at=started_at,
            steps=steps,
        )

        github_runner_job.additional_properties = d
        return github_runner_job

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
