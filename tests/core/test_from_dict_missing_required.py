"""Generated models must not raise a raw ``KeyError`` when an API response omits a
required field.

A partial or version-skewed response body that drops a required field used to make
the generated ``from_dict`` raise ``KeyError("<field>")`` deep inside the installed
``blaxel`` package. The last-chance Sentry hook then reported it (with the field name
scrubbed) as the recurring ``KeyError: Unhandled SDK exception`` issue
(SDK-PYTHON-140, and the same class before it). Required fields whose construct can
absorb a missing value now degrade -- scalars and enums to ``UNSET``, nested models to
``None`` and lists to ``[]`` -- instead of crashing the caller.

Error models keep requiring every field so a malformed error response still surfaces
loudly (the typed-error contract from PM-2046); that behaviour is pinned separately in
``test_blaxel_error.py``.
"""

import json

import pytest

from blaxel.core.client.models.agent import Agent
from blaxel.core.client.models.job_volume import JobVolume
from blaxel.core.client.models.job_volume_type import JobVolumeType
from blaxel.core.client.models.sandbox_error import SandboxError
from blaxel.core.client.models.sandbox_restore_response import SandboxRestoreResponse
from blaxel.core.client.types import UNSET as CP_UNSET
from blaxel.core.sandbox.client.models.directory import Directory
from blaxel.core.sandbox.client.models.error_response import ErrorResponse
from blaxel.core.sandbox.client.models.find_response import FindResponse
from blaxel.core.sandbox.client.models.health_response import HealthResponse
from blaxel.core.sandbox.client.models.process_response import ProcessResponse
from blaxel.core.sandbox.client.models.process_response_status import (
    ProcessResponseStatus,
)
from blaxel.core.sandbox.client.types import UNSET as SB_UNSET


class TestMissingRequiredFieldDegrades:
    """A missing required field deserializes to a benign default rather than raising."""

    def test_missing_required_scalar_is_unset(self):
        # "name" is required; a response that omits it must not raise KeyError.
        restore = SandboxRestoreResponse.from_dict({"snapshotId": "snap-1"})
        assert restore is not None
        assert restore.name is CP_UNSET
        assert restore.snapshot_id == "snap-1"

    def test_missing_required_nested_model_is_none(self):
        # "metadata"/"spec" are required nested objects; absent -> None, not KeyError.
        agent = Agent.from_dict({"events": []})
        assert agent is not None
        assert agent.metadata is None
        assert agent.spec is None

    def test_missing_required_enum_is_unset(self):
        proc = ProcessResponse.from_dict({"pid": "1"})
        assert proc is not None
        assert proc.status is SB_UNSET

    def test_present_enum_still_constructs(self):
        proc = ProcessResponse.from_dict({"pid": "1", "status": "running"})
        assert proc is not None
        assert proc.status == ProcessResponseStatus.RUNNING

    def test_missing_required_dual_key_field_is_unset(self):
        # Both the camelCase wire name and the snake_case name are absent.
        volume = JobVolume.from_dict({"name": "vol"})
        assert volume is not None
        assert volume.mount_path is CP_UNSET
        assert volume.type_ is CP_UNSET

    def test_present_dual_key_field_reads_either_casing(self):
        value = next(iter(JobVolumeType)).value
        camel = JobVolume.from_dict({"name": "vol", "mountPath": "/m", "sizeMb": 1, "type": value})
        snake = JobVolume.from_dict(
            {"name": "vol", "mount_path": "/m", "size_mb": 1, "type_": value}
        )
        assert camel is not None and snake is not None
        assert camel.mount_path == "/m"
        assert snake.mount_path == "/m"
        assert camel.type_ == JobVolumeType(value)

    def test_missing_required_list_is_empty(self):
        directory = Directory.from_dict({"name": "dir", "path": "/dir"})
        assert directory is not None
        assert directory.files == []
        assert directory.subdirectories == []

    def test_missing_required_list_of_models_is_empty(self):
        response = FindResponse.from_dict({"total": 0})
        assert response is not None
        assert response.matches == []

    def test_present_list_still_constructs_items(self):
        directory = Directory.from_dict(
            {
                "name": "dir",
                "path": "/dir",
                "files": [{"name": "a", "path": "/dir/a"}],
                "subdirectories": [],
            }
        )
        assert directory is not None
        assert len(directory.files) == 1
        assert directory.files[0].name == "a"


class TestPartialModelRoundTrips:
    """A model read from a partial response serializes back without the missing keys."""

    def test_missing_nested_model_is_left_out_of_to_dict(self):
        agent = Agent.from_dict({"events": []})
        assert agent is not None
        out = agent.to_dict()
        assert "metadata" not in out
        assert "spec" not in out
        json.dumps(out)

    def test_missing_enum_and_scalars_are_left_out_of_to_dict(self):
        proc = ProcessResponse.from_dict({"pid": "1"})
        assert proc is not None
        out = proc.to_dict()
        assert out["pid"] == "1"
        assert "status" not in out
        assert "exitCode" not in out
        json.dumps(out)

    def test_missing_dual_key_nested_model_is_left_out_of_to_dict(self):
        # The case from the review: lastUpgrade missing used to crash on None.to_dict().
        health = HealthResponse.from_dict({"status": "ok"})
        assert health is not None
        assert health.last_upgrade is None
        out = health.to_dict()
        assert out == {"status": "ok"}
        json.dumps(out)

    def test_full_model_still_serializes_every_required_key(self):
        proc = ProcessResponse.from_dict(
            {
                "pid": "1",
                "status": "running",
                "command": "ls",
                "completedAt": "",
                "exitCode": 0,
                "logs": "",
                "name": "p",
                "startedAt": "",
                "workingDir": "/",
            }
        )
        assert proc is not None
        out = proc.to_dict()
        assert out["status"] == "running"
        assert out["exitCode"] == 0
        assert out["name"] == "p"


class TestErrorModelsStillRequireFields:
    """Error models keep raising on a schema mismatch (the PM-2046 typed-error contract)."""

    def test_sandbox_error_missing_code_still_raises(self):
        with pytest.raises(KeyError):
            SandboxError.from_dict({"error": {"message": "nope"}})

    def test_error_response_missing_error_still_raises(self):
        with pytest.raises(KeyError):
            ErrorResponse.from_dict({"unexpected": "shape"})
