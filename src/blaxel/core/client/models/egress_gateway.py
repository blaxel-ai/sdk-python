from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.status import Status
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.core_event import CoreEvent
    from ..models.egress_gateway_metadata import EgressGatewayMetadata
    from ..models.egress_gateway_spec import EgressGatewaySpec


T = TypeVar("T", bound="EgressGateway")


@_attrs_define
class EgressGateway:
    """An egress gateway that manages outbound traffic routing within a VPC. Multiple egress IPs can be allocated from a
    single gateway.

        Attributes:
            metadata (EgressGatewayMetadata): Metadata for an egress gateway resource including workspace, VPC, and name
            spec (EgressGatewaySpec): Specification for an egress gateway including region and capacity configuration
            events (list[CoreEvent] | Unset): Events happening on a resource deployed on Blaxel
            status (Status | Unset): Deployment status of a resource deployed on Blaxel
    """

    metadata: EgressGatewayMetadata
    spec: EgressGatewaySpec
    events: list[CoreEvent] | Unset = UNSET
    status: Status | Unset = UNSET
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

        events: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.events, Unset):
            events = []
            for componentsschemas_core_events_item_data in self.events:
                if type(componentsschemas_core_events_item_data) is dict:
                    componentsschemas_core_events_item = componentsschemas_core_events_item_data
                else:
                    componentsschemas_core_events_item = (
                        componentsschemas_core_events_item_data.to_dict()
                    )
                events.append(componentsschemas_core_events_item)

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if metadata is not UNSET:
            field_dict["metadata"] = metadata
        if spec is not UNSET:
            field_dict["spec"] = spec
        if events is not UNSET:
            field_dict["events"] = events
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.core_event import CoreEvent  # noqa: PLC0415
        from ..models.egress_gateway_metadata import EgressGatewayMetadata  # noqa: PLC0415
        from ..models.egress_gateway_spec import EgressGatewaySpec  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        metadata = EgressGatewayMetadata.from_dict(d.pop("metadata", UNSET))

        spec = EgressGatewaySpec.from_dict(d.pop("spec", UNSET))

        events = []
        _events = d.pop("events", UNSET)
        for componentsschemas_core_events_item_data in _events or []:
            componentsschemas_core_events_item = CoreEvent.from_dict(
                componentsschemas_core_events_item_data
            )

            events.append(componentsschemas_core_events_item)

        _status = d.pop("status", UNSET)
        status: Status | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = Status(_status)

        egress_gateway = cls(
            metadata=metadata,
            spec=spec,
            events=events,
            status=status,
        )

        egress_gateway.additional_properties = d
        return egress_gateway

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
