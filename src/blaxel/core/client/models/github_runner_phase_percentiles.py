from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.github_runner_queue_phases import GithubRunnerQueuePhases


T = TypeVar("T", bound="GithubRunnerPhasePercentiles")


@_attrs_define
class GithubRunnerPhasePercentiles:
    """Median and 95th percentile seconds of each phase between GitHub queueing a job and a runner picking it up, nearest
    rank, over the jobs that ran on the runner Blaxel started for them.

        Attributes:
            jobs (int): Jobs the percentiles come from, those that ran on the runner Blaxel started for them with every
                phase measured. Example: 12.
            p50 (GithubRunnerQueuePhases): Seconds of each phase between GitHub queueing a job and a runner picking it up,
                as an average or a percentile.
            p95 (GithubRunnerQueuePhases): Seconds of each phase between GitHub queueing a job and a runner picking it up,
                as an average or a percentile.
    """

    jobs: int
    p50: GithubRunnerQueuePhases
    p95: GithubRunnerQueuePhases
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        jobs = self.jobs

        if type(self.p50) is dict:
            p50 = self.p50
        else:
            p50 = self.p50.to_dict()

        if type(self.p95) is dict:
            p95 = self.p95
        else:
            p95 = self.p95.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "jobs": jobs,
                "p50": p50,
                "p95": p95,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.github_runner_queue_phases import GithubRunnerQueuePhases  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        jobs = d.pop("jobs")

        p50 = GithubRunnerQueuePhases.from_dict(d.pop("p50"))

        p95 = GithubRunnerQueuePhases.from_dict(d.pop("p95"))

        github_runner_phase_percentiles = cls(
            jobs=jobs,
            p50=p50,
            p95=p95,
        )

        github_runner_phase_percentiles.additional_properties = d
        return github_runner_phase_percentiles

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
