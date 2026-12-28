from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_current_job import GithubRunnerCurrentJob


T = TypeVar("T", bound="GithubRunnerSandbox")


@_attrs_define
class GithubRunnerSandbox:
    """A runner sandbox of the workspace and the GitHub jobs it ran in a window of days.

    Attributes:
        jobs (int): Jobs the sandbox ran in the window.
        label (str): The runs-on label the sandbox serves.
        last_job_at (str): When the sandbox last started a job.
        memory_mb (int): Memory in MB the sandbox gets.
        repository (str): Repository the sandbox runs jobs of, as owner/name.
        runner (str): Runner named by the label.
        sandbox (str): Name of the sandbox in the workspace.
        vcpu (int): vCPUs the sandbox gets.
        current_job (GithubRunnerCurrentJob | Unset): The GitHub job a runner sandbox is running or about to run.
    """

    jobs: int
    label: str
    last_job_at: str
    memory_mb: int
    repository: str
    runner: str
    sandbox: str
    vcpu: int
    current_job: GithubRunnerCurrentJob | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        jobs = self.jobs

        label = self.label

        last_job_at = self.last_job_at

        memory_mb = self.memory_mb

        repository = self.repository

        runner = self.runner

        sandbox = self.sandbox

        vcpu = self.vcpu

        current_job: dict[str, Any] | Unset = UNSET
        if (
            self.current_job
            and not isinstance(self.current_job, Unset)
            and not isinstance(self.current_job, dict)
        ):
            current_job = self.current_job.to_dict()
        elif self.current_job and isinstance(self.current_job, dict):
            current_job = self.current_job

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "jobs": jobs,
                "label": label,
                "lastJobAt": last_job_at,
                "memoryMb": memory_mb,
                "repository": repository,
                "runner": runner,
                "sandbox": sandbox,
                "vcpu": vcpu,
            }
        )
        if current_job is not UNSET:
            field_dict["currentJob"] = current_job

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_current_job import GithubRunnerCurrentJob  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        jobs = d.pop("jobs")

        label = d.pop("label")

        last_job_at = d.pop("lastJobAt") if "lastJobAt" in d else d.pop("last_job_at")

        memory_mb = d.pop("memoryMb") if "memoryMb" in d else d.pop("memory_mb")

        repository = d.pop("repository")

        runner = d.pop("runner")

        sandbox = d.pop("sandbox")

        vcpu = d.pop("vcpu")

        _current_job = d.pop("currentJob", d.pop("current_job", UNSET))
        current_job: GithubRunnerCurrentJob | Unset
        if isinstance(_current_job, Unset):
            current_job = UNSET
        else:
            current_job = GithubRunnerCurrentJob.from_dict(_current_job)

        github_runner_sandbox = cls(
            jobs=jobs,
            label=label,
            last_job_at=last_job_at,
            memory_mb=memory_mb,
            repository=repository,
            runner=runner,
            sandbox=sandbox,
            vcpu=vcpu,
            current_job=current_job,
        )

        github_runner_sandbox.additional_properties = d
        return github_runner_sandbox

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
