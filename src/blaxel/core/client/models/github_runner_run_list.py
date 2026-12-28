from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_run import GithubRunnerRun


T = TypeVar("T", bound="GithubRunnerRunList")


@_attrs_define
class GithubRunnerRunList:
    """GitHub Actions workflow runs of the workspace whose jobs asked for Blaxel runners, over a window of days, newest
    first. Each run holds only its jobs that asked for a Blaxel runner.

        Attributes:
            data (list[GithubRunnerRun]): The workflow runs, newest first, at most 100.
            days (int): Number of days of the window. Example: 7.
            truncated (bool): True when the window holds more runs than returned. The newest are returned.
            repositories (list[str] | Unset): Repositories of the window's jobs, sorted. At most 100.
            workflows (list[str] | Unset): Workflow names of the window's jobs, sorted. At most 100.
    """

    data: list[GithubRunnerRun]
    days: int
    truncated: bool
    repositories: list[str] | Unset = UNSET
    workflows: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        data = []
        for data_item_data in self.data:
            if type(data_item_data) is dict:
                data_item = data_item_data
            else:
                data_item = data_item_data.to_dict()
            data.append(data_item)

        days = self.days

        truncated = self.truncated

        repositories: list[str] | Unset = UNSET
        if not isinstance(self.repositories, Unset):
            repositories = self.repositories

        workflows: list[str] | Unset = UNSET
        if not isinstance(self.workflows, Unset):
            workflows = self.workflows

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "data": data,
                "days": days,
                "truncated": truncated,
            }
        )
        if repositories is not UNSET:
            field_dict["repositories"] = repositories
        if workflows is not UNSET:
            field_dict["workflows"] = workflows

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_run import GithubRunnerRun  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        data = []
        _data = d.pop("data")
        for data_item_data in _data:
            data_item = GithubRunnerRun.from_dict(data_item_data)

            data.append(data_item)

        days = d.pop("days")

        truncated = d.pop("truncated")

        repositories = cast(list[str], d.pop("repositories", UNSET))

        workflows = cast(list[str], d.pop("workflows", UNSET))

        github_runner_run_list = cls(
            data=data,
            days=days,
            truncated=truncated,
            repositories=repositories,
            workflows=workflows,
        )

        github_runner_run_list.additional_properties = d
        return github_runner_run_list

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
