from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GithubRunnerJobStartAttempt")


@_attrs_define
class GithubRunnerJobStartAttempt:
    """An attempt by Blaxel to start a runner for a GitHub Actions job.

    Attributes:
        ended_at (str | Unset): When the attempt ended, with the runner process started or with an error.
        error (str | Unset): Why the attempt could not start a runner. Empty when the runner started.
        sandbox (str | Unset): Name of the runner sandbox in the workspace that the attempt used.
        started_at (str | Unset): When the attempt began.
    """

    ended_at: str | Unset = UNSET
    error: str | Unset = UNSET
    sandbox: str | Unset = UNSET
    started_at: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ended_at = self.ended_at

        error = self.error

        sandbox = self.sandbox

        started_at = self.started_at

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if ended_at is not UNSET:
            field_dict["endedAt"] = ended_at
        if error is not UNSET:
            field_dict["error"] = error
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        ended_at = d.pop("endedAt", d.pop("ended_at", UNSET))

        error = d.pop("error", UNSET)

        sandbox = d.pop("sandbox", UNSET)

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        github_runner_job_start_attempt = cls(
            ended_at=ended_at,
            error=error,
            sandbox=sandbox,
            started_at=started_at,
        )

        github_runner_job_start_attempt.additional_properties = d
        return github_runner_job_start_attempt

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
