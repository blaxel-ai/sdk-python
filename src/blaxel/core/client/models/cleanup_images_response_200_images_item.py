from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CleanupImagesResponse200ImagesItem")


@_attrs_define
class CleanupImagesResponse200ImagesItem:
    """
    Attributes:
        fully_removed (bool | Unset): True when no tag is left, so the image is removed completely
        kept_tags (int | Unset): Number of tags the image keeps
        name (str | Unset): Image name
        resource_type (str | Unset): Image resource type
        tags (list[str] | Unset): Tags deleted (with dryRun, to delete)
    """

    fully_removed: bool | Unset = UNSET
    kept_tags: int | Unset = UNSET
    name: str | Unset = UNSET
    resource_type: str | Unset = UNSET
    tags: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        fully_removed = self.fully_removed

        kept_tags = self.kept_tags

        name = self.name

        resource_type = self.resource_type

        tags: list[str] | Unset = UNSET
        if not isinstance(self.tags, Unset):
            tags = self.tags

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if fully_removed is not UNSET:
            field_dict["fullyRemoved"] = fully_removed
        if kept_tags is not UNSET:
            field_dict["keptTags"] = kept_tags
        if name is not UNSET:
            field_dict["name"] = name
        if resource_type is not UNSET:
            field_dict["resourceType"] = resource_type
        if tags is not UNSET:
            field_dict["tags"] = tags

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        fully_removed = d.pop("fullyRemoved", d.pop("fully_removed", UNSET))

        kept_tags = d.pop("keptTags", d.pop("kept_tags", UNSET))

        name = d.pop("name", UNSET)

        resource_type = d.pop("resourceType", d.pop("resource_type", UNSET))

        tags = cast(list[str], d.pop("tags", UNSET))

        cleanup_images_response_200_images_item = cls(
            fully_removed=fully_removed,
            kept_tags=kept_tags,
            name=name,
            resource_type=resource_type,
            tags=tags,
        )

        cleanup_images_response_200_images_item.additional_properties = d
        return cleanup_images_response_200_images_item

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
