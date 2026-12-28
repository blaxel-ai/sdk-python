from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GithubRunnerBinding")


@_attrs_define
class GithubRunnerBinding:
    """A GitHub App installation connected to the workspace. Workflow jobs of the installation's repositories whose runs-on
    label is blaxel or blaxel-<runner>[-<vcpu>] run in the workspace's sandboxes. An installation is connected to one
    workspace at a time; to connect it elsewhere, disconnect it from its workspace first.

        Attributes:
            created_at (str | Unset): The date and time when the resource was created
            updated_at (str | Unset): The date and time when the resource was updated
            created_by (str | Unset): The user or service account who created the resource
            updated_by (str | Unset): The user or service account who updated the resource
            installation_id (str | Unset): ID of the GitHub App installation, taken from the request path.
            organization (str | Unset): Login of the GitHub organization or user that owns the installation, as GitHub
                reports it. Example: my-org.
            volume_size_mb (int | Unset): Size in MB of the cache volume each runner sandbox gets: 40 GB, or the largest
                ephemeral volume the workspace's account may create when that is smaller. 0 when the account may not create one,
                and runners then work on the sandbox's own disk. Set when the installation is connected, and again when it is
                connected anew. Example: 40960.
            workspace (str | Unset): Workspace whose sandboxes run the jobs.
    """

    created_at: str | Unset = UNSET
    updated_at: str | Unset = UNSET
    created_by: str | Unset = UNSET
    updated_by: str | Unset = UNSET
    installation_id: str | Unset = UNSET
    organization: str | Unset = UNSET
    volume_size_mb: int | Unset = UNSET
    workspace: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at = self.created_at

        updated_at = self.updated_at

        created_by = self.created_by

        updated_by = self.updated_by

        installation_id = self.installation_id

        organization = self.organization

        volume_size_mb = self.volume_size_mb

        workspace = self.workspace

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if created_at is not UNSET:
            field_dict["createdAt"] = created_at
        if updated_at is not UNSET:
            field_dict["updatedAt"] = updated_at
        if created_by is not UNSET:
            field_dict["createdBy"] = created_by
        if updated_by is not UNSET:
            field_dict["updatedBy"] = updated_by
        if installation_id is not UNSET:
            field_dict["installationId"] = installation_id
        if organization is not UNSET:
            field_dict["organization"] = organization
        if volume_size_mb is not UNSET:
            field_dict["volumeSizeMb"] = volume_size_mb
        if workspace is not UNSET:
            field_dict["workspace"] = workspace

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        created_at = d.pop("createdAt", d.pop("created_at", UNSET))

        updated_at = d.pop("updatedAt", d.pop("updated_at", UNSET))

        created_by = d.pop("createdBy", d.pop("created_by", UNSET))

        updated_by = d.pop("updatedBy", d.pop("updated_by", UNSET))

        installation_id = d.pop("installationId", d.pop("installation_id", UNSET))

        organization = d.pop("organization", UNSET)

        volume_size_mb = d.pop("volumeSizeMb", d.pop("volume_size_mb", UNSET))

        workspace = d.pop("workspace", UNSET)

        github_runner_binding = cls(
            created_at=created_at,
            updated_at=updated_at,
            created_by=created_by,
            updated_by=updated_by,
            installation_id=installation_id,
            organization=organization,
            volume_size_mb=volume_size_mb,
            workspace=workspace,
        )

        github_runner_binding.additional_properties = d
        return github_runner_binding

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
