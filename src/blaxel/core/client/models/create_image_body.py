from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CreateImageBody")


@_attrs_define
class CreateImageBody:
    """
    Attributes:
        name (str): Name of the image to build
        resource_type (str): Resource type (agent, function, sandbox, job)
        docker_config (str | Unset): Docker configuration JSON containing credentials for the source registry.
        generation (str | Unset): Runtime generation (e.g., mk3). Defaults to mk3 if not specified.
        image (str | Unset): A pre-built Docker image reference (e.g., docker.io/myorg/myimage:latest). References with
            a registry hostname start an asynchronous import that downloads and converts the image for the resource runtime.
        memory_mb (int | Unset): Memory for the registry import worker in MiB. Only supported when image is a registry
            reference. When omitted, the platform default is used. Example: 16384.
        tag (str | Unset): Tag for the imported image. Only supported when image is a registry reference. When omitted,
            a tag is derived from the build inputs. Tags are immutable, so a tag that already exists is rejected. latest,
            pending and failed are reserved. Example: v1.2.0.
        volume_mb (int | Unset): Temporary scratch disk for the registry import worker in MiB. Only supported when image
            is a registry reference. When omitted, the platform default is used. Set to 0 to use memory-backed scratch.
            Positive values are not supported for HIPAA workspaces. Example: 32768.
    """

    name: str
    resource_type: str
    docker_config: str | Unset = UNSET
    generation: str | Unset = UNSET
    image: str | Unset = UNSET
    memory_mb: int | Unset = UNSET
    tag: str | Unset = UNSET
    volume_mb: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        resource_type = self.resource_type

        docker_config = self.docker_config

        generation = self.generation

        image = self.image

        memory_mb = self.memory_mb

        tag = self.tag

        volume_mb = self.volume_mb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if name is not UNSET:
            field_dict["name"] = name
        if resource_type is not UNSET:
            field_dict["resourceType"] = resource_type
        if docker_config is not UNSET:
            field_dict["dockerConfig"] = docker_config
        if generation is not UNSET:
            field_dict["generation"] = generation
        if image is not UNSET:
            field_dict["image"] = image
        if memory_mb is not UNSET:
            field_dict["memoryMb"] = memory_mb
        if tag is not UNSET:
            field_dict["tag"] = tag
        if volume_mb is not UNSET:
            field_dict["volumeMb"] = volume_mb

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        name = d.pop("name", UNSET)

        resource_type = d.pop("resourceType", d.pop("resource_type", UNSET))

        docker_config = d.pop("dockerConfig", d.pop("docker_config", UNSET))

        generation = d.pop("generation", UNSET)

        image = d.pop("image", UNSET)

        memory_mb = d.pop("memoryMb", d.pop("memory_mb", UNSET))

        tag = d.pop("tag", UNSET)

        volume_mb = d.pop("volumeMb", d.pop("volume_mb", UNSET))

        create_image_body = cls(
            name=name,
            resource_type=resource_type,
            docker_config=docker_config,
            generation=generation,
            image=image,
            memory_mb=memory_mb,
            tag=tag,
            volume_mb=volume_mb,
        )

        create_image_body.additional_properties = d
        return create_image_body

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
