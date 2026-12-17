from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.process_response_status import ProcessResponseStatus
from ..types import UNSET, Unset

T = TypeVar("T", bound="ProcessResponse")


@_attrs_define
class ProcessResponse:
    """
    Attributes:
        command (str):  Example: ls -la.
        completed_at (str): Completion time, same format as startedAt. Empty string while the process runs Example: Wed,
            01 Jan 2023 12:01:00 GMT.
        exit_code (int):  Example: 0.
        logs (str):  Example: logs output.
        name (str):  Example: my-process.
        pid (str):  Example: 1234.
        started_at (str): Start time as an HTTP date (RFC 1123, e.g. Wed, 01 Jan 2023 12:00:00 GMT) Example: Wed, 01 Jan
            2023 12:00:00 GMT.
        status (ProcessResponseStatus):  Example: running.
        stderr (str):  Example: stderr output.
        stdout (str):  Example: stdout output.
        working_dir (str):  Example: /home/user.
        keep_alive (bool | Unset): Whether scale-to-zero is disabled for this process Example: False.
        max_restarts (int | Unset):  Example: 3.
        restart_count (int | Unset):  Example: 2.
        restart_on_failure (bool | Unset):  Example: True.
        stdin (bool | Unset): Whether the process was started with a writable stdin pipe Example: False.
    """

    command: str
    completed_at: str
    exit_code: int
    logs: str
    name: str
    pid: str
    started_at: str
    status: ProcessResponseStatus
    stderr: str
    stdout: str
    working_dir: str
    keep_alive: bool | Unset = UNSET
    max_restarts: int | Unset = UNSET
    restart_count: int | Unset = UNSET
    restart_on_failure: bool | Unset = UNSET
    stdin: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        command = self.command

        completed_at = self.completed_at

        exit_code = self.exit_code

        logs = self.logs

        name = self.name

        pid = self.pid

        started_at = self.started_at

        status: Any = UNSET
        if self.status is not None and not isinstance(self.status, Unset):
            status = self.status.value

        stderr = self.stderr

        stdout = self.stdout

        working_dir = self.working_dir

        keep_alive = self.keep_alive

        max_restarts = self.max_restarts

        restart_count = self.restart_count

        restart_on_failure = self.restart_on_failure

        stdin = self.stdin

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if command is not UNSET:
            field_dict["command"] = command
        if completed_at is not UNSET:
            field_dict["completedAt"] = completed_at
        if exit_code is not UNSET:
            field_dict["exitCode"] = exit_code
        if logs is not UNSET:
            field_dict["logs"] = logs
        if name is not UNSET:
            field_dict["name"] = name
        if pid is not UNSET:
            field_dict["pid"] = pid
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at
        if status is not UNSET:
            field_dict["status"] = status
        if stderr is not UNSET:
            field_dict["stderr"] = stderr
        if stdout is not UNSET:
            field_dict["stdout"] = stdout
        if working_dir is not UNSET:
            field_dict["workingDir"] = working_dir
        if keep_alive is not UNSET:
            field_dict["keepAlive"] = keep_alive
        if max_restarts is not UNSET:
            field_dict["maxRestarts"] = max_restarts
        if restart_count is not UNSET:
            field_dict["restartCount"] = restart_count
        if restart_on_failure is not UNSET:
            field_dict["restartOnFailure"] = restart_on_failure
        if stdin is not UNSET:
            field_dict["stdin"] = stdin

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        command = d.pop("command", UNSET)

        completed_at = d.pop("completedAt", d.pop("completed_at", UNSET))

        exit_code = d.pop("exitCode", d.pop("exit_code", UNSET))

        logs = d.pop("logs", UNSET)

        name = d.pop("name", UNSET)

        pid = d.pop("pid", UNSET)

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        _status = d.pop("status", UNSET)
        status: ProcessResponseStatus | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = ProcessResponseStatus(_status)

        stderr = d.pop("stderr", UNSET)

        stdout = d.pop("stdout", UNSET)

        working_dir = d.pop("workingDir", d.pop("working_dir", UNSET))

        keep_alive = d.pop("keepAlive", d.pop("keep_alive", UNSET))

        max_restarts = d.pop("maxRestarts", d.pop("max_restarts", UNSET))

        restart_count = d.pop("restartCount", d.pop("restart_count", UNSET))

        restart_on_failure = d.pop("restartOnFailure", d.pop("restart_on_failure", UNSET))

        stdin = d.pop("stdin", UNSET)

        process_response = cls(
            command=command,
            completed_at=completed_at,
            exit_code=exit_code,
            logs=logs,
            name=name,
            pid=pid,
            started_at=started_at,
            status=status,
            stderr=stderr,
            stdout=stdout,
            working_dir=working_dir,
            keep_alive=keep_alive,
            max_restarts=max_restarts,
            restart_count=restart_count,
            restart_on_failure=restart_on_failure,
            stdin=stdin,
        )

        process_response.additional_properties = d
        return process_response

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
