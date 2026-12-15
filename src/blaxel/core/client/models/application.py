from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.application_spec import ApplicationSpec
    from ..models.core_event import CoreEvent
    from ..models.metadata import Metadata


T = TypeVar("T", bound="Application")


@_attrs_define
class Application:
    """Long-running application deployment that runs your custom code as a publicly accessible endpoint. Applications are
    always public and use mk3 generation.

        Attributes:
            metadata (Metadata): Common metadata fields shared by all Blaxel resources including name, labels, timestamps,
                and ownership information
            spec (ApplicationSpec): Configuration for an application including revision management, URL routing, and
                deployment region
            events (list[CoreEvent] | Unset): Events happening on a resource deployed on Blaxel
            node_generation (str | Unset): Infrastructure generation this application is deployed on (mk3.0 or mk3.1).
            status (str | Unset): Application status computed from events
    """

    metadata: Metadata
    spec: ApplicationSpec
    events: list[CoreEvent] | Unset = UNSET
    node_generation: str | Unset = UNSET
    status: str | Unset = UNSET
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

        node_generation = self.node_generation

        status = self.status

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if metadata is not UNSET:
            field_dict["metadata"] = metadata
        if spec is not UNSET:
            field_dict["spec"] = spec
        if events is not UNSET:
            field_dict["events"] = events
        if node_generation is not UNSET:
            field_dict["nodeGeneration"] = node_generation
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.application_spec import ApplicationSpec  # noqa: PLC0415
        from ..models.core_event import CoreEvent  # noqa: PLC0415
        from ..models.metadata import Metadata  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        metadata = Metadata.from_dict(d.pop("metadata", UNSET))

        spec = ApplicationSpec.from_dict(d.pop("spec", UNSET))

        events = []
        _events = d.pop("events", UNSET)
        for componentsschemas_core_events_item_data in _events or []:
            componentsschemas_core_events_item = CoreEvent.from_dict(
                componentsschemas_core_events_item_data
            )

            events.append(componentsschemas_core_events_item)

        node_generation = d.pop("nodeGeneration", d.pop("node_generation", UNSET))

        status = d.pop("status", UNSET)

        application = cls(
            metadata=metadata,
            spec=spec,
            events=events,
            node_generation=node_generation,
            status=status,
        )

        application.additional_properties = d
        return application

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
