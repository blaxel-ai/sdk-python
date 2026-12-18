from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GithubRunnerAnalyticsTotals")


@_attrs_define
class GithubRunnerAnalyticsTotals:
    """Totals of the completed GitHub runner jobs of an analytics window.

    Attributes:
        average_duration_seconds (float): Average seconds from a job's start to its completion.
        average_queue_seconds (float): Average seconds from a job being queued to a runner picking it up.
        cancelled (int): Jobs that were cancelled.
        failed (int): Jobs that failed, timed out or failed to start.
        jobs (int): Completed jobs that ran, those skipped or neutral left out.
        minutes (float): Minutes the jobs ran, from their start to their completion.
        queue_seconds_p50 (float): Median seconds from a job being queued to a runner picking it up, nearest rank, over
            the jobs averageQueueSeconds averages.
        queue_seconds_p95 (float): 95th percentile seconds from a job being queued to a runner picking it up, nearest
            rank, over the jobs averageQueueSeconds averages.
        skipped (int): Completed jobs that never ran because GitHub skipped them or concluded them neutral. They count
            toward no other number.
        succeeded (int): Jobs that succeeded.
        success_rate (float): Share of the jobs that succeeded among those that succeeded or failed, from 0 to 1.
            Cancelled jobs are left out.
    """

    average_duration_seconds: float
    average_queue_seconds: float
    cancelled: int
    failed: int
    jobs: int
    minutes: float
    queue_seconds_p50: float
    queue_seconds_p95: float
    skipped: int
    succeeded: int
    success_rate: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        average_duration_seconds = self.average_duration_seconds

        average_queue_seconds = self.average_queue_seconds

        cancelled = self.cancelled

        failed = self.failed

        jobs = self.jobs

        minutes = self.minutes

        queue_seconds_p50 = self.queue_seconds_p50

        queue_seconds_p95 = self.queue_seconds_p95

        skipped = self.skipped

        succeeded = self.succeeded

        success_rate = self.success_rate

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "averageDurationSeconds": average_duration_seconds,
                "averageQueueSeconds": average_queue_seconds,
                "cancelled": cancelled,
                "failed": failed,
                "jobs": jobs,
                "minutes": minutes,
                "queueSecondsP50": queue_seconds_p50,
                "queueSecondsP95": queue_seconds_p95,
                "skipped": skipped,
                "succeeded": succeeded,
                "successRate": success_rate,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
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

        failed = d.pop("failed")

        jobs = d.pop("jobs")

        minutes = d.pop("minutes")

        queue_seconds_p50 = (
            d.pop("queueSecondsP50") if "queueSecondsP50" in d else d.pop("queue_seconds_p50")
        )

        queue_seconds_p95 = (
            d.pop("queueSecondsP95") if "queueSecondsP95" in d else d.pop("queue_seconds_p95")
        )

        skipped = d.pop("skipped")

        succeeded = d.pop("succeeded")

        success_rate = d.pop("successRate") if "successRate" in d else d.pop("success_rate")

        github_runner_analytics_totals = cls(
            average_duration_seconds=average_duration_seconds,
            average_queue_seconds=average_queue_seconds,
            cancelled=cancelled,
            failed=failed,
            jobs=jobs,
            minutes=minutes,
            queue_seconds_p50=queue_seconds_p50,
            queue_seconds_p95=queue_seconds_p95,
            skipped=skipped,
            succeeded=succeeded,
            success_rate=success_rate,
        )

        github_runner_analytics_totals.additional_properties = d
        return github_runner_analytics_totals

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
