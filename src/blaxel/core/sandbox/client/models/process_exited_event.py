from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.process_exited_event_status import ProcessExitedEventStatus
from ..models.process_exited_event_type import ProcessExitedEventType
from ..types import UNSET, Unset

T = TypeVar("T", bound="ProcessExitedEvent")


@_attrs_define
class ProcessExitedEvent:
    """Body of the process.exited webhook, POSTed to the callbackUrl of POST /process when the process ends for good (not
    on auto-restart). Headers: X-Blaxel-Signature is sha256=<hex HMAC-SHA256 of the raw body, keyed with
    callbackSecret>, X-Blaxel-Timestamp is the send time in Unix seconds. Verify the signature on the raw body before
    parsing it.

        Attributes:
            type_ (ProcessExitedEventType):  Example: process.exited.
            pid (str):  Example: 1234.
            name (str):  Example: my-process.
            command (str):  Example: npm run build.
            exit_code (int):  Example: 0.
            status (ProcessExitedEventStatus): Final status of the process Example: completed.
            started_at (str): Start time (RFC 3339) Example: 2026-01-01T12:00:00Z.
            completed_at (None | str): End time (RFC 3339) Example: 2026-01-01T12:00:05Z.
            timestamp (int): Send time in Unix seconds, same value as the X-Blaxel-Timestamp header Example: 1767268805.
            sandbox (str | Unset): Name of the sandbox the process ran in, when known Example: my-sandbox.
    """

    type_: ProcessExitedEventType
    pid: str
    name: str
    command: str
    exit_code: int
    status: ProcessExitedEventStatus
    started_at: str
    completed_at: None | str
    timestamp: int
    sandbox: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_: Any = UNSET
        if self.type_ is not None and not isinstance(self.type_, Unset):
            type_ = self.type_.value

        pid = self.pid

        name = self.name

        command = self.command

        exit_code = self.exit_code

        status: Any = UNSET
        if self.status is not None and not isinstance(self.status, Unset):
            status = self.status.value

        started_at = self.started_at

        completed_at: None | str
        completed_at = self.completed_at

        timestamp = self.timestamp

        sandbox = self.sandbox

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "completedAt": completed_at,
            }
        )
        if type_ is not UNSET:
            field_dict["type"] = type_
        if pid is not UNSET:
            field_dict["pid"] = pid
        if name is not UNSET:
            field_dict["name"] = name
        if command is not UNSET:
            field_dict["command"] = command
        if exit_code is not UNSET:
            field_dict["exitCode"] = exit_code
        if status is not UNSET:
            field_dict["status"] = status
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at
        if timestamp is not UNSET:
            field_dict["timestamp"] = timestamp
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        _type_ = d.pop("type", d.pop("type_", UNSET))
        type_: ProcessExitedEventType | Unset
        if isinstance(_type_, Unset) or _type_ == "":
            type_ = UNSET
        else:
            type_ = ProcessExitedEventType(_type_)

        pid = d.pop("pid", UNSET)

        name = d.pop("name", UNSET)

        command = d.pop("command", UNSET)

        exit_code = d.pop("exitCode", d.pop("exit_code", UNSET))

        _status = d.pop("status", UNSET)
        status: ProcessExitedEventStatus | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = ProcessExitedEventStatus(_status)

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        def _parse_completed_at(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        completed_at = _parse_completed_at(
            d.pop("completedAt") if "completedAt" in d else d.pop("completed_at")
        )

        timestamp = d.pop("timestamp", UNSET)

        sandbox = d.pop("sandbox", UNSET)

        process_exited_event = cls(
            type_=type_,
            pid=pid,
            name=name,
            command=command,
            exit_code=exit_code,
            status=status,
            started_at=started_at,
            completed_at=completed_at,
            timestamp=timestamp,
            sandbox=sandbox,
        )

        process_exited_event.additional_properties = d
        return process_exited_event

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
