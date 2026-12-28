from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.github_runner_analytics_day import GithubRunnerAnalyticsDay
    from ..models.github_runner_analytics_totals import GithubRunnerAnalyticsTotals
    from ..models.github_runner_duration_bucket import GithubRunnerDurationBucket
    from ..models.github_runner_failing_job import GithubRunnerFailingJob
    from ..models.github_runner_phase_percentiles import GithubRunnerPhasePercentiles
    from ..models.github_runner_queue_phases import GithubRunnerQueuePhases
    from ..models.github_runner_slow_job import GithubRunnerSlowJob


T = TypeVar("T", bound="GithubRunnerAnalytics")


@_attrs_define
class GithubRunnerAnalytics:
    """Analytics of the completed GitHub runner jobs of the workspace over a window of days.

    Attributes:
        daily (list[GithubRunnerAnalyticsDay]): Every day of the window, oldest first, days without jobs included.
        days (int): Number of days in the window, today included. Example: 30.
        duration_buckets (list[GithubRunnerDurationBucket]): Number of jobs by duration.
        failing_jobs (list[GithubRunnerFailingJob]): Up to 5 jobs with the most failed runs, a job being a repository,
            workflow and job name. Jobs that never failed are left out.
        from_ (str): Start of the window, midnight UTC of its first day.
        phase_percentiles (GithubRunnerPhasePercentiles): Median and 95th percentile seconds of each phase between
            GitHub queueing a job and a runner picking it up, nearest rank, over the jobs that ran on the runner Blaxel
            started for them.
        queue_phases (GithubRunnerQueuePhases): Seconds of each phase between GitHub queueing a job and a runner picking
            it up, as an average or a percentile.
        sampled (bool): True only when the window held more completed jobs than the analysis reads, over 200000; it then
            covers the latest 200000.
        slowest_jobs (list[GithubRunnerSlowJob]): The 5 jobs with the longest average duration, a job being a
            repository, workflow and job name.
        to (str): End of the window, the time of the request.
        totals (GithubRunnerAnalyticsTotals): Totals of the completed GitHub runner jobs of an analytics window.
        previous (GithubRunnerAnalyticsTotals | Unset): Totals of the completed GitHub runner jobs of an analytics
            window.
    """

    daily: list[GithubRunnerAnalyticsDay]
    days: int
    duration_buckets: list[GithubRunnerDurationBucket]
    failing_jobs: list[GithubRunnerFailingJob]
    from_: str
    phase_percentiles: GithubRunnerPhasePercentiles
    queue_phases: GithubRunnerQueuePhases
    sampled: bool
    slowest_jobs: list[GithubRunnerSlowJob]
    to: str
    totals: GithubRunnerAnalyticsTotals
    previous: GithubRunnerAnalyticsTotals | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        daily = []
        for daily_item_data in self.daily:
            if type(daily_item_data) is dict:
                daily_item = daily_item_data
            else:
                daily_item = daily_item_data.to_dict()
            daily.append(daily_item)

        days = self.days

        duration_buckets = []
        for duration_buckets_item_data in self.duration_buckets:
            if type(duration_buckets_item_data) is dict:
                duration_buckets_item = duration_buckets_item_data
            else:
                duration_buckets_item = duration_buckets_item_data.to_dict()
            duration_buckets.append(duration_buckets_item)

        failing_jobs = []
        for failing_jobs_item_data in self.failing_jobs:
            if type(failing_jobs_item_data) is dict:
                failing_jobs_item = failing_jobs_item_data
            else:
                failing_jobs_item = failing_jobs_item_data.to_dict()
            failing_jobs.append(failing_jobs_item)

        from_ = self.from_

        if type(self.phase_percentiles) is dict:
            phase_percentiles = self.phase_percentiles
        else:
            phase_percentiles = self.phase_percentiles.to_dict()

        if type(self.queue_phases) is dict:
            queue_phases = self.queue_phases
        else:
            queue_phases = self.queue_phases.to_dict()

        sampled = self.sampled

        slowest_jobs = []
        for slowest_jobs_item_data in self.slowest_jobs:
            if type(slowest_jobs_item_data) is dict:
                slowest_jobs_item = slowest_jobs_item_data
            else:
                slowest_jobs_item = slowest_jobs_item_data.to_dict()
            slowest_jobs.append(slowest_jobs_item)

        to = self.to

        if type(self.totals) is dict:
            totals = self.totals
        else:
            totals = self.totals.to_dict()

        previous: dict[str, Any] | Unset = UNSET
        if (
            self.previous
            and not isinstance(self.previous, Unset)
            and not isinstance(self.previous, dict)
        ):
            previous = self.previous.to_dict()
        elif self.previous and isinstance(self.previous, dict):
            previous = self.previous

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "daily": daily,
                "days": days,
                "durationBuckets": duration_buckets,
                "failingJobs": failing_jobs,
                "from": from_,
                "phasePercentiles": phase_percentiles,
                "queuePhases": queue_phases,
                "sampled": sampled,
                "slowestJobs": slowest_jobs,
                "to": to,
                "totals": totals,
            }
        )
        if previous is not UNSET:
            field_dict["previous"] = previous

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_analytics_day import GithubRunnerAnalyticsDay  # noqa: PLC0415
        from ..models.github_runner_analytics_totals import GithubRunnerAnalyticsTotals  # noqa: PLC0415
        from ..models.github_runner_duration_bucket import GithubRunnerDurationBucket  # noqa: PLC0415
        from ..models.github_runner_failing_job import GithubRunnerFailingJob  # noqa: PLC0415
        from ..models.github_runner_phase_percentiles import GithubRunnerPhasePercentiles  # noqa: PLC0415
        from ..models.github_runner_queue_phases import GithubRunnerQueuePhases  # noqa: PLC0415
        from ..models.github_runner_slow_job import GithubRunnerSlowJob  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        daily = []
        _daily = d.pop("daily")
        for daily_item_data in _daily:
            daily_item = GithubRunnerAnalyticsDay.from_dict(daily_item_data)

            daily.append(daily_item)

        days = d.pop("days")

        duration_buckets = []
        _duration_buckets = (
            d.pop("durationBuckets") if "durationBuckets" in d else d.pop("duration_buckets")
        )
        for duration_buckets_item_data in _duration_buckets:
            duration_buckets_item = GithubRunnerDurationBucket.from_dict(duration_buckets_item_data)

            duration_buckets.append(duration_buckets_item)

        failing_jobs = []
        _failing_jobs = d.pop("failingJobs") if "failingJobs" in d else d.pop("failing_jobs")
        for failing_jobs_item_data in _failing_jobs:
            failing_jobs_item = GithubRunnerFailingJob.from_dict(failing_jobs_item_data)

            failing_jobs.append(failing_jobs_item)

        from_ = d.pop("from") if "from" in d else d.pop("from_")

        phase_percentiles = GithubRunnerPhasePercentiles.from_dict(
            d.pop("phasePercentiles") if "phasePercentiles" in d else d.pop("phase_percentiles")
        )

        queue_phases = GithubRunnerQueuePhases.from_dict(
            d.pop("queuePhases") if "queuePhases" in d else d.pop("queue_phases")
        )

        sampled = d.pop("sampled")

        slowest_jobs = []
        _slowest_jobs = d.pop("slowestJobs") if "slowestJobs" in d else d.pop("slowest_jobs")
        for slowest_jobs_item_data in _slowest_jobs:
            slowest_jobs_item = GithubRunnerSlowJob.from_dict(slowest_jobs_item_data)

            slowest_jobs.append(slowest_jobs_item)

        to = d.pop("to")

        totals = GithubRunnerAnalyticsTotals.from_dict(d.pop("totals"))

        _previous = d.pop("previous", UNSET)
        previous: GithubRunnerAnalyticsTotals | Unset
        if isinstance(_previous, Unset):
            previous = UNSET
        else:
            previous = GithubRunnerAnalyticsTotals.from_dict(_previous)

        github_runner_analytics = cls(
            daily=daily,
            days=days,
            duration_buckets=duration_buckets,
            failing_jobs=failing_jobs,
            from_=from_,
            phase_percentiles=phase_percentiles,
            queue_phases=queue_phases,
            sampled=sampled,
            slowest_jobs=slowest_jobs,
            to=to,
            totals=totals,
            previous=previous,
        )

        github_runner_analytics.additional_properties = d
        return github_runner_analytics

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
