from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.custom_domain_metadata import CustomDomainMetadata
    from ..models.custom_domain_spec import CustomDomainSpec


T = TypeVar("T", bound="CustomDomain")


@_attrs_define
class CustomDomain:
    """Custom domain for preview deployments
    The custom domain represents a base domain (e.g., example.com) that will be used
    to serve preview deployments. Each preview will be accessible at a subdomain:
    <preview-id>.preview.<base-domain> (e.g., abc123.preview.example.com)

        Attributes:
            metadata (CustomDomainMetadata): Custom domain metadata
            spec (CustomDomainSpec): Custom domain specification
    """

    metadata: CustomDomainMetadata
    spec: CustomDomainSpec
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        metadata: Any = UNSET
        if self.metadata is not None and not isinstance(self.metadata, Unset):
            if type(self.metadata) is dict:
                metadata = self.metadata
            else:
                metadata = self.metadata.to_dict()

        spec: Any = UNSET
        if self.spec is not None and not isinstance(self.spec, Unset):
            if type(self.spec) is dict:
                spec = self.spec
            else:
                spec = self.spec.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if metadata is not UNSET:
            field_dict["metadata"] = metadata
        if spec is not UNSET:
            field_dict["spec"] = spec

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.custom_domain_metadata import CustomDomainMetadata  # noqa: PLC0415
        from ..models.custom_domain_spec import CustomDomainSpec  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        metadata = CustomDomainMetadata.from_dict(d.pop("metadata", UNSET))

        spec = CustomDomainSpec.from_dict(d.pop("spec", UNSET))

        custom_domain = cls(
            metadata=metadata,
            spec=spec,
        )

        custom_domain.additional_properties = d
        return custom_domain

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
