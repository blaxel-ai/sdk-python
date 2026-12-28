from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.github_runner_label_size import GithubRunnerLabelSize
    from ..models.github_runner_setup_installation import GithubRunnerSetupInstallation


T = TypeVar("T", bound="GithubRunnerSetup")


@_attrs_define
class GithubRunnerSetup:
    """What the workspace needs to connect GitHub App installations to Blaxel runners.

    Attributes:
        github_account_connected (bool): True when the caller connected a GitHub account to Blaxel.
        install_url (str): Page on GitHub that installs the Blaxel GitHub App. Example:
            https://github.com/apps/blaxel/installations/new.
        installations (list[GithubRunnerSetupInstallation]): Installations of the Blaxel GitHub App the caller's GitHub
            account can see, at most 100. Empty when no GitHub account is connected.
        label_sizes (list[GithubRunnerLabelSize]): The label sizes, 1, 2, 4 and 8, with the vCPUs and memory a runner of
            each size gets in this workspace.
        link_github_url (str): URL that starts connecting a GitHub account to Blaxel. Append &final_uri= and a path of
            the console to come back to it.
    """

    github_account_connected: bool
    install_url: str
    installations: list[GithubRunnerSetupInstallation]
    label_sizes: list[GithubRunnerLabelSize]
    link_github_url: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        github_account_connected = self.github_account_connected

        install_url = self.install_url

        installations = []
        for installations_item_data in self.installations:
            if type(installations_item_data) is dict:
                installations_item = installations_item_data
            else:
                installations_item = installations_item_data.to_dict()
            installations.append(installations_item)

        label_sizes = []
        for label_sizes_item_data in self.label_sizes:
            if type(label_sizes_item_data) is dict:
                label_sizes_item = label_sizes_item_data
            else:
                label_sizes_item = label_sizes_item_data.to_dict()
            label_sizes.append(label_sizes_item)

        link_github_url = self.link_github_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "githubAccountConnected": github_account_connected,
                "installUrl": install_url,
                "installations": installations,
                "labelSizes": label_sizes,
                "linkGithubUrl": link_github_url,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_label_size import GithubRunnerLabelSize  # noqa: PLC0415
        from ..models.github_runner_setup_installation import GithubRunnerSetupInstallation  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        github_account_connected = (
            d.pop("githubAccountConnected")
            if "githubAccountConnected" in d
            else d.pop("github_account_connected")
        )

        install_url = d.pop("installUrl") if "installUrl" in d else d.pop("install_url")

        installations = []
        _installations = d.pop("installations")
        for installations_item_data in _installations:
            installations_item = GithubRunnerSetupInstallation.from_dict(installations_item_data)

            installations.append(installations_item)

        label_sizes = []
        _label_sizes = d.pop("labelSizes") if "labelSizes" in d else d.pop("label_sizes")
        for label_sizes_item_data in _label_sizes:
            label_sizes_item = GithubRunnerLabelSize.from_dict(label_sizes_item_data)

            label_sizes.append(label_sizes_item)

        link_github_url = (
            d.pop("linkGithubUrl") if "linkGithubUrl" in d else d.pop("link_github_url")
        )

        github_runner_setup = cls(
            github_account_connected=github_account_connected,
            install_url=install_url,
            installations=installations,
            label_sizes=label_sizes,
            link_github_url=link_github_url,
        )

        github_runner_setup.additional_properties = d
        return github_runner_setup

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
