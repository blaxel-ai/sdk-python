from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.sandbox_state import SandboxState
from ..models.status import Status
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.core_event import CoreEvent
    from ..models.metadata import Metadata
    from ..models.sandbox_archive import SandboxArchive
    from ..models.sandbox_infrastructure_error import SandboxInfrastructureError
    from ..models.sandbox_spec import SandboxSpec


T = TypeVar("T", bound="Sandbox")


@_attrs_define
class Sandbox:
    """Lightweight virtual machine for secure AI code execution. Sandboxes resume from standby in under 25ms and
    automatically scale to zero after inactivity, preserving memory state including running processes and filesystem.

        Attributes:
            metadata (Metadata): Common metadata fields shared by all Blaxel resources including name, labels, timestamps,
                and ownership information
            spec (SandboxSpec): Configuration for a sandbox including its image, memory, ports, region, and lifecycle
                policies
            archive (SandboxArchive | Unset): State of the filesystem archive of a sandbox. An archive holds the writable
                filesystem changes and the process configurations of the sandbox, not its memory, so restoring it produces a
                sandbox with the same disk state and freshly started processes.
            errors (list[SandboxInfrastructureError] | Unset): Infrastructure failures recorded on the sandbox, oldest first
                (read-only, managed by the system)
            events (list[CoreEvent] | Unset): Events happening on a resource deployed on Blaxel
            expires_in (int | Unset): Time in seconds until the sandbox is automatically deleted based on TTL and lifecycle
                policies. Only present for sandboxes with lifecycle configured.
            last_used_at (str | Unset): Last time the sandbox was used (read-only, managed by the system)
            node_generation (str | Unset): Infrastructure generation this sandbox is deployed on (mk3.0 or mk3.1).
            state (SandboxState | Unset): Current state of the sandbox (read-only, managed by the system)
            status (Status | Unset): Deployment status of a resource deployed on Blaxel
    """

    metadata: Metadata
    spec: SandboxSpec
    archive: SandboxArchive | Unset = UNSET
    errors: list[SandboxInfrastructureError] | Unset = UNSET
    events: list[CoreEvent] | Unset = UNSET
    expires_in: int | Unset = UNSET
    last_used_at: str | Unset = UNSET
    node_generation: str | Unset = UNSET
    state: SandboxState | Unset = UNSET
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

        archive: dict[str, Any] | Unset = UNSET
        if (
            self.archive
            and not isinstance(self.archive, Unset)
            and not isinstance(self.archive, dict)
        ):
            archive = self.archive.to_dict()
        elif self.archive and isinstance(self.archive, dict):
            archive = self.archive

        errors: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.errors, Unset):
            errors = []
            for errors_item_data in self.errors:
                if type(errors_item_data) is dict:
                    errors_item = errors_item_data
                else:
                    errors_item = errors_item_data.to_dict()
                errors.append(errors_item)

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

        expires_in = self.expires_in

        last_used_at = self.last_used_at

        node_generation = self.node_generation

        state: str | Unset = UNSET
        if not isinstance(self.state, Unset):
            state = self.state.value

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
        if archive is not UNSET:
            field_dict["archive"] = archive
        if errors is not UNSET:
            field_dict["errors"] = errors
        if events is not UNSET:
            field_dict["events"] = events
        if expires_in is not UNSET:
            field_dict["expiresIn"] = expires_in
        if last_used_at is not UNSET:
            field_dict["lastUsedAt"] = last_used_at
        if node_generation is not UNSET:
            field_dict["nodeGeneration"] = node_generation
        if state is not UNSET:
            field_dict["state"] = state
        if status is not UNSET:
            field_dict["status"] = status

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.core_event import CoreEvent  # noqa: PLC0415
        from ..models.metadata import Metadata  # noqa: PLC0415
        from ..models.sandbox_archive import SandboxArchive  # noqa: PLC0415
        from ..models.sandbox_infrastructure_error import (
            SandboxInfrastructureError,  # noqa: PLC0415
        )
        from ..models.sandbox_spec import SandboxSpec  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        metadata = Metadata.from_dict(d.pop("metadata", UNSET))

        spec = SandboxSpec.from_dict(d.pop("spec", UNSET))

        _archive = d.pop("archive", UNSET)
        archive: SandboxArchive | Unset
        if isinstance(_archive, Unset):
            archive = UNSET
        else:
            archive = SandboxArchive.from_dict(_archive)

        errors = []
        _errors = d.pop("errors", UNSET)
        for errors_item_data in _errors or []:
            errors_item = SandboxInfrastructureError.from_dict(errors_item_data)

            errors.append(errors_item)

        events = []
        _events = d.pop("events", UNSET)
        for componentsschemas_core_events_item_data in _events or []:
            componentsschemas_core_events_item = CoreEvent.from_dict(
                componentsschemas_core_events_item_data
            )

            events.append(componentsschemas_core_events_item)

        expires_in = d.pop("expiresIn", d.pop("expires_in", UNSET))

        last_used_at = d.pop("lastUsedAt", d.pop("last_used_at", UNSET))

        node_generation = d.pop("nodeGeneration", d.pop("node_generation", UNSET))

        _state = d.pop("state", UNSET)
        state: SandboxState | Unset
        if isinstance(_state, Unset) or _state == "":
            state = UNSET
        else:
            state = SandboxState(_state)

        _status = d.pop("status", UNSET)
        status: Status | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = Status(_status)

        sandbox = cls(
            metadata=metadata,
            spec=spec,
            archive=archive,
            errors=errors,
            events=events,
            expires_in=expires_in,
            last_used_at=last_used_at,
            node_generation=node_generation,
            state=state,
            status=status,
        )

        sandbox.additional_properties = d
        return sandbox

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
