from __future__ import annotations

import datetime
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
            started_at (datetime.datetime): Start time (RFC 3339) Example: 2026-01-01T12:00:00Z.
            completed_at (datetime.datetime | None): End time (RFC 3339) Example: 2026-01-01T12:00:05Z.
            timestamp (int): Send time in Unix seconds, same value as the X-Blaxel-Timestamp header Example: 1767268805.
            sandbox (str | Unset): Name of the sandbox the process ran in, when known Example: my-sandbox.
    """

    type_: ProcessExitedEventType
    pid: str
    name: str
    command: str
    exit_code: int
    status: ProcessExitedEventStatus
    started_at: datetime.datetime
    completed_at: datetime.datetime | None
    timestamp: int
    sandbox: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_.value

        pid = self.pid

        name = self.name

        command = self.command

        exit_code = self.exit_code

        status = self.status.value

        started_at = self.started_at.isoformat()

        completed_at: None | str
        if isinstance(self.completed_at, datetime.datetime):
            completed_at = self.completed_at.isoformat()
        else:
            completed_at = self.completed_at

        timestamp = self.timestamp

        sandbox = self.sandbox

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "type": type_,
                "pid": pid,
                "name": name,
                "command": command,
                "exitCode": exit_code,
                "status": status,
                "startedAt": started_at,
                "completedAt": completed_at,
                "timestamp": timestamp,
            }
        )
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        type_ = ProcessExitedEventType(d.pop("type") if "type" in d else d.pop("type_"))

        pid = d.pop("pid")

        name = d.pop("name")

        command = d.pop("command")

        exit_code = d.pop("exitCode") if "exitCode" in d else d.pop("exit_code")

        status = ProcessExitedEventStatus(d.pop("status"))

        started_at = datetime.datetime.fromisoformat(
            d.pop("startedAt") if "startedAt" in d else d.pop("started_at")
        )

        def _parse_completed_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                completed_at_type_0 = datetime.datetime.fromisoformat(data)

                return completed_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        completed_at = _parse_completed_at(
            d.pop("completedAt") if "completedAt" in d else d.pop("completed_at")
        )

        timestamp = d.pop("timestamp")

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
