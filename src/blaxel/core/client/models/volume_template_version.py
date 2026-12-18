from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.volume_template_version_status import VolumeTemplateVersionStatus
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.volume_template_source import VolumeTemplateSource


T = TypeVar("T", bound="VolumeTemplateVersion")


@_attrs_define
class VolumeTemplateVersion:
    """Volume template version tracking individual versions of template content

    Attributes:
        bucket (str | Unset): S3 bucket name where this version is stored
        content_size (int | Unset): Size of the template content in bytes
        name (str | Unset): Name of the template version
        region (str | Unset): AWS region where this version is stored
        source (VolumeTemplateSource | Unset): What a volume template is built from, on the hosts that run its
            sandboxes. A host that does not have the template yet downloads the archives and unpacks them into the
            template's volume, then runs the command in a build VM with that volume mounted at the sandbox's mount path, and
            keeps the result. Each distinct source is a version of the template.
        status (VolumeTemplateVersionStatus | Unset): Status of the version (CREATED, READY, FAILED)
        template_name (str | Unset): Template name this version belongs to
        version_id (str | Unset): S3 version ID for this template version
        workspace (str | Unset): Workspace name
    """

    bucket: str | Unset = UNSET
    content_size: int | Unset = UNSET
    name: str | Unset = UNSET
    region: str | Unset = UNSET
    source: VolumeTemplateSource | Unset = UNSET
    status: VolumeTemplateVersionStatus | Unset = UNSET
    template_name: str | Unset = UNSET
    version_id: str | Unset = UNSET
    workspace: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        bucket = self.bucket

        content_size = self.content_size

        name = self.name

        region = self.region

        source: dict[str, Any] | Unset = UNSET
        if self.source and not isinstance(self.source, Unset) and not isinstance(self.source, dict):
            source = self.source.to_dict()
        elif self.source and isinstance(self.source, dict):
            source = self.source

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        template_name = self.template_name

        version_id = self.version_id

        workspace = self.workspace

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if bucket is not UNSET:
            field_dict["bucket"] = bucket
        if content_size is not UNSET:
            field_dict["contentSize"] = content_size
        if name is not UNSET:
            field_dict["name"] = name
        if region is not UNSET:
            field_dict["region"] = region
        if source is not UNSET:
            field_dict["source"] = source
        if status is not UNSET:
            field_dict["status"] = status
        if template_name is not UNSET:
            field_dict["templateName"] = template_name
        if version_id is not UNSET:
            field_dict["versionId"] = version_id
        if workspace is not UNSET:
            field_dict["workspace"] = workspace

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.volume_template_source import VolumeTemplateSource  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        bucket = d.pop("bucket", UNSET)

        content_size = d.pop("contentSize", d.pop("content_size", UNSET))

        name = d.pop("name", UNSET)

        region = d.pop("region", UNSET)

        _source = d.pop("source", UNSET)
        source: VolumeTemplateSource | Unset
        if isinstance(_source, Unset):
            source = UNSET
        else:
            source = VolumeTemplateSource.from_dict(_source)

        _status = d.pop("status", UNSET)
        status: VolumeTemplateVersionStatus | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = VolumeTemplateVersionStatus(_status)

        template_name = d.pop("templateName", d.pop("template_name", UNSET))

        version_id = d.pop("versionId", d.pop("version_id", UNSET))

        workspace = d.pop("workspace", UNSET)

        volume_template_version = cls(
            bucket=bucket,
            content_size=content_size,
            name=name,
            region=region,
            source=source,
            status=status,
            template_name=template_name,
            version_id=version_id,
            workspace=workspace,
        )

        volume_template_version.additional_properties = d
        return volume_template_version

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
