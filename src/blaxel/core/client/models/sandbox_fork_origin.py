from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="SandboxForkOrigin")


@_attrs_define
class SandboxForkOrigin:
    """The sandbox (and snapshot, when there was one) a forked sandbox was created from. It is a link kept for context: the
    fork does not depend on either, and both may have been deleted since.

        Attributes:
            sandbox (str | Unset): Name of the sandbox the fork was created from. For a fork of a snapshot, the sandbox that
                snapshot was captured from. Example: my-sandbox.
            snapshot_id (str | Unset): Identifier of the snapshot the fork was created from. Empty when the fork copied the
                source sandbox's live state directly. Example: snap_abc123.
    """

    sandbox: str | Unset = UNSET
    snapshot_id: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        sandbox = self.sandbox

        snapshot_id = self.snapshot_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox
        if snapshot_id is not UNSET:
            field_dict["snapshotId"] = snapshot_id

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        sandbox = d.pop("sandbox", UNSET)

        snapshot_id = d.pop("snapshotId", d.pop("snapshot_id", UNSET))

        sandbox_fork_origin = cls(
            sandbox=sandbox,
            snapshot_id=snapshot_id,
        )

        sandbox_fork_origin.additional_properties = d
        return sandbox_fork_origin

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
