from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_sandbox import GithubRunnerSandbox


T = TypeVar("T", bound="GithubRunnerSandboxList")


@_attrs_define
class GithubRunnerSandboxList:
    """Runner sandboxes that ran a GitHub job in a window of days, most recent first.

    Attributes:
        data (list[GithubRunnerSandbox]): The runner sandboxes.
        labels (list[str] | Unset): runs-on labels of the window's jobs, sorted. At most 100.
        repositories (list[str] | Unset): Repositories that ran jobs on Blaxel runners in the window, sorted, including
            those whose sandboxes are gone. At most 100.
        workflows (list[str] | Unset): Workflow names of the window's jobs, sorted. At most 100.
    """

    data: list[GithubRunnerSandbox]
    labels: list[str] | Unset = UNSET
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

        labels: list[str] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels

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
            }
        )
        if labels is not UNSET:
            field_dict["labels"] = labels
        if repositories is not UNSET:
            field_dict["repositories"] = repositories
        if workflows is not UNSET:
            field_dict["workflows"] = workflows

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_sandbox import GithubRunnerSandbox  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        data = []
        _data = d.pop("data")
        for data_item_data in _data:
            data_item = GithubRunnerSandbox.from_dict(data_item_data)

            data.append(data_item)

        labels = cast(list[str], d.pop("labels", UNSET))

        repositories = cast(list[str], d.pop("repositories", UNSET))

        workflows = cast(list[str], d.pop("workflows", UNSET))

        github_runner_sandbox_list = cls(
            data=data,
            labels=labels,
            repositories=repositories,
            workflows=workflows,
        )

        github_runner_sandbox_list.additional_properties = d
        return github_runner_sandbox_list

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
