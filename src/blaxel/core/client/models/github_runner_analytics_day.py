from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.github_runner_phase_percentiles import GithubRunnerPhasePercentiles


T = TypeVar("T", bound="GithubRunnerAnalyticsDay")


@_attrs_define
class GithubRunnerAnalyticsDay:
    """Completed GitHub runner jobs of one UTC day.

    Attributes:
        average_duration_seconds (float): Average seconds the jobs ran.
        average_queue_seconds (float): Average seconds from a job being queued to a runner picking it up.
        cancelled (int): Jobs that were cancelled.
        date (str): The day, as YYYY-MM-DD in UTC. Example: 2026-11-25.
        failed (int): Jobs that failed, timed out or failed to start.
        minutes (float): Minutes the jobs ran.
        phase_percentiles (GithubRunnerPhasePercentiles): Median and 95th percentile seconds of each phase between
            GitHub queueing a job and a runner picking it up, nearest rank, over the jobs that ran on the runner Blaxel
            started for them.
        skipped (int): Completed jobs that never ran because GitHub skipped them or concluded them neutral.
        succeeded (int): Jobs that succeeded.
    """

    average_duration_seconds: float
    average_queue_seconds: float
    cancelled: int
    date: str
    failed: int
    minutes: float
    phase_percentiles: GithubRunnerPhasePercentiles
    skipped: int
    succeeded: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        average_duration_seconds = self.average_duration_seconds

        average_queue_seconds = self.average_queue_seconds

        cancelled = self.cancelled

        date = self.date

        failed = self.failed

        minutes = self.minutes

        if type(self.phase_percentiles) is dict:
            phase_percentiles = self.phase_percentiles
        else:
            phase_percentiles = self.phase_percentiles.to_dict()

        skipped = self.skipped

        succeeded = self.succeeded

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "averageDurationSeconds": average_duration_seconds,
                "averageQueueSeconds": average_queue_seconds,
                "cancelled": cancelled,
                "date": date,
                "failed": failed,
                "minutes": minutes,
                "phasePercentiles": phase_percentiles,
                "skipped": skipped,
                "succeeded": succeeded,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_phase_percentiles import GithubRunnerPhasePercentiles  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        average_duration_seconds = (
            d.pop("averageDurationSeconds")
            if "averageDurationSeconds" in d
            else d.pop("average_duration_seconds")
        )

        average_queue_seconds = (
            d.pop("averageQueueSeconds")
            if "averageQueueSeconds" in d
            else d.pop("average_queue_seconds")
        )

        cancelled = d.pop("cancelled")

        date = d.pop("date")

        failed = d.pop("failed")

        minutes = d.pop("minutes")

        phase_percentiles = GithubRunnerPhasePercentiles.from_dict(
            d.pop("phasePercentiles") if "phasePercentiles" in d else d.pop("phase_percentiles")
        )

        skipped = d.pop("skipped")

        succeeded = d.pop("succeeded")

        github_runner_analytics_day = cls(
            average_duration_seconds=average_duration_seconds,
            average_queue_seconds=average_queue_seconds,
            cancelled=cancelled,
            date=date,
            failed=failed,
            minutes=minutes,
            phase_percentiles=phase_percentiles,
            skipped=skipped,
            succeeded=succeeded,
        )

        github_runner_analytics_day.additional_properties = d
        return github_runner_analytics_day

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
