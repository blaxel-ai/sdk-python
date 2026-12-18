from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.volume_template_source import VolumeTemplateSource


T = TypeVar("T", bound="VolumeTemplateSpec")


@_attrs_define
class VolumeTemplateSpec:
    """Volume template specification

    Attributes:
        default_size (int | Unset): Default size of the volume in MB
        description (str | Unset): Description of the volume template
        source (VolumeTemplateSource | Unset): What a volume template is built from, on the hosts that run its
            sandboxes. A host that does not have the template yet downloads the archives and unpacks them into the
            template's volume, then runs the command in a build VM with that volume mounted at the sandbox's mount path, and
            keeps the result. Each distinct source is a version of the template.
    """

    default_size: int | Unset = UNSET
    description: str | Unset = UNSET
    source: VolumeTemplateSource | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        default_size = self.default_size

        description = self.description

        source: dict[str, Any] | Unset = UNSET
        if self.source and not isinstance(self.source, Unset) and not isinstance(self.source, dict):
            source = self.source.to_dict()
        elif self.source and isinstance(self.source, dict):
            source = self.source

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if default_size is not UNSET:
            field_dict["defaultSize"] = default_size
        if description is not UNSET:
            field_dict["description"] = description
        if source is not UNSET:
            field_dict["source"] = source

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.volume_template_source import VolumeTemplateSource  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        default_size = d.pop("defaultSize", d.pop("default_size", UNSET))

        description = d.pop("description", UNSET)

        _source = d.pop("source", UNSET)
        source: VolumeTemplateSource | Unset
        if isinstance(_source, Unset):
            source = UNSET
        else:
            source = VolumeTemplateSource.from_dict(_source)

        volume_template_spec = cls(
            default_size=default_size,
            description=description,
            source=source,
        )

        volume_template_spec.additional_properties = d
        return volume_template_spec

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
