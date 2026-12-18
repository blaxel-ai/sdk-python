from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.github_runner_setup_installation_account_type import (
    GithubRunnerSetupInstallationAccountType,
)
from ..models.github_runner_setup_installation_repository_selection import (
    GithubRunnerSetupInstallationRepositorySelection,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="GithubRunnerSetupInstallation")


@_attrs_define
class GithubRunnerSetupInstallation:
    """An installation of the Blaxel GitHub App the caller's GitHub account can see.

    Attributes:
        account (str): Login of the GitHub account the app is installed on.
        account_type (GithubRunnerSetupInstallationAccountType): Type of the GitHub account.
        avatar_url (str): Avatar of the GitHub account.
        html_url (str): Settings page of the installation on GitHub.
        installation_id (str): ID of the installation.
        repository_selection (GithubRunnerSetupInstallationRepositorySelection): Whether the installation covers all the
            account's repositories or selected ones.
        connected_elsewhere (bool | Unset): True when the installation is connected to a workspace the caller is not a
            member of.
        connected_workspace (str | Unset): Workspace the installation is connected to, when the caller is a member of
            it. Disconnect it there before connecting it to the current workspace.
    """

    account: str
    account_type: GithubRunnerSetupInstallationAccountType
    avatar_url: str
    html_url: str
    installation_id: str
    repository_selection: GithubRunnerSetupInstallationRepositorySelection
    connected_elsewhere: bool | Unset = UNSET
    connected_workspace: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        account = self.account

        account_type = self.account_type.value

        avatar_url = self.avatar_url

        html_url = self.html_url

        installation_id = self.installation_id

        repository_selection = self.repository_selection.value

        connected_elsewhere = self.connected_elsewhere

        connected_workspace = self.connected_workspace

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "account": account,
                "accountType": account_type,
                "avatarUrl": avatar_url,
                "htmlUrl": html_url,
                "installationId": installation_id,
                "repositorySelection": repository_selection,
            }
        )
        if connected_elsewhere is not UNSET:
            field_dict["connectedElsewhere"] = connected_elsewhere
        if connected_workspace is not UNSET:
            field_dict["connectedWorkspace"] = connected_workspace

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        account = d.pop("account")

        account_type = GithubRunnerSetupInstallationAccountType(
            d.pop("accountType") if "accountType" in d else d.pop("account_type")
        )

        avatar_url = d.pop("avatarUrl") if "avatarUrl" in d else d.pop("avatar_url")

        html_url = d.pop("htmlUrl") if "htmlUrl" in d else d.pop("html_url")

        installation_id = (
            d.pop("installationId") if "installationId" in d else d.pop("installation_id")
        )

        repository_selection = GithubRunnerSetupInstallationRepositorySelection(
            d.pop("repositorySelection")
            if "repositorySelection" in d
            else d.pop("repository_selection")
        )

        connected_elsewhere = d.pop("connectedElsewhere", d.pop("connected_elsewhere", UNSET))

        connected_workspace = d.pop("connectedWorkspace", d.pop("connected_workspace", UNSET))

        github_runner_setup_installation = cls(
            account=account,
            account_type=account_type,
            avatar_url=avatar_url,
            html_url=html_url,
            installation_id=installation_id,
            repository_selection=repository_selection,
            connected_elsewhere=connected_elsewhere,
            connected_workspace=connected_workspace,
        )

        github_runner_setup_installation.additional_properties = d
        return github_runner_setup_installation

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
