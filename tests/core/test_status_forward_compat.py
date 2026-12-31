"""Server-authored lifecycle enums tolerate values the SDK predates.

The control plane owns the ``*Status`` / ``*State`` enums and adds values over
time (``Status.UNARCHIVING`` shipped with the archive feature). An SDK build
released before such a value used to raise ``ValueError: '<value>' is not a
valid Status`` the moment it deserialized any resource carrying it, failing the
whole ``from_dict`` (SDK-PYTHON-142). These lifecycle enums now map an unknown
value to a pseudo-member instead of raising, so forward-compatible status drift
never breaks deserialization. Config/request enums (e.g. ModelRuntimeGeneration)
stay strict.
"""

import pytest

from blaxel.core.client.models.model_runtime_generation import ModelRuntimeGeneration
from blaxel.core.client.models.sandbox import Sandbox
from blaxel.core.client.models.sandbox_state import SandboxState
from blaxel.core.client.models.secret_status import SecretStatus
from blaxel.core.client.models.status import Status
from blaxel.core.sandbox.client.models.process_exited_event_status import (
    ProcessExitedEventStatus,
)

SANDBOX_PAYLOAD = {
    "metadata": {"name": "fwd-compat"},
    "spec": {"runtime": {"image": "blaxel/prod-base:latest"}},
}


def test_known_status_value_still_parses():
    assert Status("UNARCHIVING") is Status.UNARCHIVING


def test_status_lookup_is_still_case_insensitive():
    assert Status("deployed") is Status.DEPLOYED


def test_unknown_status_becomes_a_pseudo_member():
    future = Status("HIBERNATING")

    assert isinstance(future, Status)
    assert future.value == "HIBERNATING"
    assert str(future) == "HIBERNATING"
    # str-enum equality means it still reads as the raw wire value...
    assert future == "HIBERNATING"
    # ...but it is not confused with any known member.
    assert future != Status.DEPLOYED
    assert future not in {Status.DEPLOYED, Status.ARCHIVED}


def test_unknown_status_round_trips_as_a_string_in_sets():
    future = Status("HIBERNATING")
    # Mirrors how the SDK's own wait logic compares statuses (string sets).
    assert future in {"HIBERNATING", "DEPLOYING"}


def test_sandbox_from_dict_survives_an_unknown_status():
    sandbox = Sandbox.from_dict({**SANDBOX_PAYLOAD, "status": "HIBERNATING"})

    assert sandbox.metadata.name == "fwd-compat"
    assert str(sandbox.status) == "HIBERNATING"
    assert sandbox.to_dict()["status"] == "HIBERNATING"


def test_sandbox_state_is_also_forward_compatible():
    state = SandboxState("SOME_FUTURE_STATE")

    assert isinstance(state, SandboxState)
    assert state.value == "SOME_FUTURE_STATE"


@pytest.mark.parametrize("enum_cls", [SecretStatus, ProcessExitedEventStatus])
def test_status_enums_added_since_are_also_forward_compatible(enum_cls):
    # Enums the API gained after the template change get the same treatment
    # once regenerated.
    value = enum_cls("SOME_FUTURE_VALUE")

    assert isinstance(value, enum_cls)
    assert value.value == "SOME_FUTURE_VALUE"


def test_config_enums_still_reject_unknown_values():
    # Scope guard: only server-authored *Status / *State lifecycle enums are
    # forward-compatible. A client-supplied config enum must still fail loudly.
    with pytest.raises(ValueError):
        ModelRuntimeGeneration("mk9")
