from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.cleanup_images_response_200_images_item import CleanupImagesResponse200ImagesItem


T = TypeVar("T", bound="CleanupImagesResponse200")


@_attrs_define
class CleanupImagesResponse200:
    """
    Attributes:
        deleted (int | Unset): Number of image tags deleted (with dryRun, to delete)
        has_more (bool | Unset): True when the cleanup stopped on its time limit before every unused image was deleted.
            Call it again to continue.
        images (list[CleanupImagesResponse200ImagesItem] | Unset): Images the cleanup deleted tags from (with dryRun,
            would delete tags from)
        message (str | Unset): Result message
        remaining (int | Unset): Number of unused images left for a next call
    """

    deleted: int | Unset = UNSET
    has_more: bool | Unset = UNSET
    images: list[CleanupImagesResponse200ImagesItem] | Unset = UNSET
    message: str | Unset = UNSET
    remaining: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        deleted = self.deleted

        has_more = self.has_more

        images: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.images, Unset):
            images = []
            for images_item_data in self.images:
                if type(images_item_data) is dict:
                    images_item = images_item_data
                else:
                    images_item = images_item_data.to_dict()
                images.append(images_item)

        message = self.message

        remaining = self.remaining

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if deleted is not UNSET:
            field_dict["deleted"] = deleted
        if has_more is not UNSET:
            field_dict["hasMore"] = has_more
        if images is not UNSET:
            field_dict["images"] = images
        if message is not UNSET:
            field_dict["message"] = message
        if remaining is not UNSET:
            field_dict["remaining"] = remaining

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.cleanup_images_response_200_images_item import (
            CleanupImagesResponse200ImagesItem,
        )  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        deleted = d.pop("deleted", UNSET)

        has_more = d.pop("hasMore", d.pop("has_more", UNSET))

        images = []
        _images = d.pop("images", UNSET)
        for images_item_data in _images or []:
            images_item = CleanupImagesResponse200ImagesItem.from_dict(images_item_data)

            images.append(images_item)

        message = d.pop("message", UNSET)

        remaining = d.pop("remaining", UNSET)

        cleanup_images_response_200 = cls(
            deleted=deleted,
            has_more=has_more,
            images=images,
            message=message,
            remaining=remaining,
        )

        cleanup_images_response_200.additional_properties = d
        return cleanup_images_response_200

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
