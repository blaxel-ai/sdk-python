from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.upgrade_status import UpgradeStatus


T = TypeVar("T", bound="HealthResponse")


@_attrs_define
class HealthResponse:
    """
    Attributes:
        arch (str):  Example: amd64.
        build_time (str): Build time in RFC 3339 (UTC), or "unknown" for builds without it Example: 2026-01-29
            17:36:52+00:00.
        git_commit (str):  Example: abc123.
        go_version (str):  Example: go1.25.0.
        last_upgrade (UpgradeStatus):
        os (str):  Example: linux.
        started_at (str): API start time in RFC 3339 Example: 2026-01-29 18:45:49+00:00.
        status (str):  Example: ok.
        upgrade_count (int):  Example: 0.
        uptime (str):  Example: 1h30m.
        uptime_seconds (float):  Example: 5400.5.
        version (str):  Example: v0.1.0.
    """

    arch: str
    build_time: str
    git_commit: str
    go_version: str
    last_upgrade: UpgradeStatus
    os: str
    started_at: str
    status: str
    upgrade_count: int
    uptime: str
    uptime_seconds: float
    version: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        arch = self.arch

        build_time = self.build_time

        git_commit = self.git_commit

        go_version = self.go_version

        last_upgrade: Any = UNSET
        if self.last_upgrade is not None and not isinstance(self.last_upgrade, Unset):
            if type(self.last_upgrade) is dict:
                last_upgrade = self.last_upgrade
            else:
                last_upgrade = self.last_upgrade.to_dict()

        os = self.os

        started_at = self.started_at

        status = self.status

        upgrade_count = self.upgrade_count

        uptime = self.uptime

        uptime_seconds = self.uptime_seconds

        version = self.version

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if arch is not UNSET:
            field_dict["arch"] = arch
        if build_time is not UNSET:
            field_dict["buildTime"] = build_time
        if git_commit is not UNSET:
            field_dict["gitCommit"] = git_commit
        if go_version is not UNSET:
            field_dict["goVersion"] = go_version
        if last_upgrade is not UNSET:
            field_dict["lastUpgrade"] = last_upgrade
        if os is not UNSET:
            field_dict["os"] = os
        if started_at is not UNSET:
            field_dict["startedAt"] = started_at
        if status is not UNSET:
            field_dict["status"] = status
        if upgrade_count is not UNSET:
            field_dict["upgradeCount"] = upgrade_count
        if uptime is not UNSET:
            field_dict["uptime"] = uptime
        if uptime_seconds is not UNSET:
            field_dict["uptimeSeconds"] = uptime_seconds
        if version is not UNSET:
            field_dict["version"] = version

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.upgrade_status import UpgradeStatus  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        arch = d.pop("arch", UNSET)

        build_time = d.pop("buildTime", d.pop("build_time", UNSET))

        git_commit = d.pop("gitCommit", d.pop("git_commit", UNSET))

        go_version = d.pop("goVersion", d.pop("go_version", UNSET))

        last_upgrade = UpgradeStatus.from_dict(d.pop("lastUpgrade", d.pop("last_upgrade", UNSET)))

        os = d.pop("os", UNSET)

        started_at = d.pop("startedAt", d.pop("started_at", UNSET))

        status = d.pop("status", UNSET)

        upgrade_count = d.pop("upgradeCount", d.pop("upgrade_count", UNSET))

        uptime = d.pop("uptime", UNSET)

        uptime_seconds = d.pop("uptimeSeconds", d.pop("uptime_seconds", UNSET))

        version = d.pop("version", UNSET)

        health_response = cls(
            arch=arch,
            build_time=build_time,
            git_commit=git_commit,
            go_version=go_version,
            last_upgrade=last_upgrade,
            os=os,
            started_at=started_at,
            status=status,
            upgrade_count=upgrade_count,
            uptime=uptime,
            uptime_seconds=uptime_seconds,
            version=version,
        )

        health_response.additional_properties = d
        return health_response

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
