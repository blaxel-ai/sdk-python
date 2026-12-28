from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GithubRunnerQueuePhases")


@_attrs_define
class GithubRunnerQueuePhases:
    """Seconds of each phase between GitHub queueing a job and a runner picking it up, as an average or a percentile.

    Attributes:
        github_seconds (float): From GitHub queueing the job to Blaxel receiving it.
        pickup_seconds (float): From the runner process starting to the runner picking the job up.
        runner_seconds (float): From the sandbox answering to the runner process starting.
        sandbox_seconds (float): From Blaxel receiving the job to its runner sandbox answering.
    """

    github_seconds: float
    pickup_seconds: float
    runner_seconds: float
    sandbox_seconds: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        github_seconds = self.github_seconds

        pickup_seconds = self.pickup_seconds

        runner_seconds = self.runner_seconds

        sandbox_seconds = self.sandbox_seconds

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "githubSeconds": github_seconds,
                "pickupSeconds": pickup_seconds,
                "runnerSeconds": runner_seconds,
                "sandboxSeconds": sandbox_seconds,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        github_seconds = d.pop("githubSeconds") if "githubSeconds" in d else d.pop("github_seconds")

        pickup_seconds = d.pop("pickupSeconds") if "pickupSeconds" in d else d.pop("pickup_seconds")

        runner_seconds = d.pop("runnerSeconds") if "runnerSeconds" in d else d.pop("runner_seconds")

        sandbox_seconds = (
            d.pop("sandboxSeconds") if "sandboxSeconds" in d else d.pop("sandbox_seconds")
        )

        github_runner_queue_phases = cls(
            github_seconds=github_seconds,
            pickup_seconds=pickup_seconds,
            runner_seconds=runner_seconds,
            sandbox_seconds=sandbox_seconds,
        )

        github_runner_queue_phases.additional_properties = d
        return github_runner_queue_phases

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
