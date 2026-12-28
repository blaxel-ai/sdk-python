from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.github_runner_job_log_state import GithubRunnerJobLogState

T = TypeVar("T", bound="GithubRunnerJobLog")


@_attrs_define
class GithubRunnerJobLog:
    """The end of a GitHub runner job's log, read from GitHub once the job has finished.

    Attributes:
        state (GithubRunnerJobLogState): ready when the log was read, running while the job has not finished, missing
            when GitHub no longer keeps it, unreadable when GitHub did not answer.
        text (str): The log as GitHub writes it, each line starting with its UTC timestamp; its last 1 MiB, from a line
            start, when it is longer.
        truncated (bool): Whether the text is only the end of a longer log.
    """

    state: GithubRunnerJobLogState
    text: str
    truncated: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        state = self.state.value

        text = self.text

        truncated = self.truncated

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "state": state,
                "text": text,
                "truncated": truncated,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        state = GithubRunnerJobLogState(d.pop("state"))

        text = d.pop("text")

        truncated = d.pop("truncated")

        github_runner_job_log = cls(
            state=state,
            text=text,
            truncated=truncated,
        )

        github_runner_job_log.additional_properties = d
        return github_runner_job_log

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
