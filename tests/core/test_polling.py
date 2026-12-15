import pytest

from blaxel.core.common import backoff
from blaxel.core.common.backoff import (
    ARCHIVE_POLL_MAX_INTERVAL_SECONDS,
    POLL_MAX_INTERVAL_SECONDS,
    backoff_delay_seconds,
    poll_delay_seconds,
)
from blaxel.core.image import image as image_module
from blaxel.core.image.image import ImageInstance


def test_delay_is_the_interval_until_the_operation_starts():
    assert poll_delay_seconds(0, 3.0) == 3.0
    assert poll_delay_seconds(0, 60.0) == 60.0


def test_delay_doubles_from_the_interval_up_to_the_cap():
    for attempt, target in [(1, 3.0), (2, 6.0), (3, 12.0), (20, POLL_MAX_INTERVAL_SECONDS)]:
        for _ in range(50):
            delay = poll_delay_seconds(attempt, 3.0)
            assert target <= delay <= target + 3.0


@pytest.mark.parametrize("interval", [0.5, 2.0, 3.0, 60.0])
def test_delay_is_never_below_the_interval(interval):
    for attempt in range(0, 30):
        for _ in range(200):
            assert poll_delay_seconds(attempt, interval) >= interval


def test_delays_are_jittered():
    assert len({poll_delay_seconds(5, 2.0) for _ in range(20)}) > 1


def test_interval_above_the_cap_is_kept_and_zero_means_no_wait():
    assert 60 <= poll_delay_seconds(10, 60.0) <= 120
    assert poll_delay_seconds(3, 0) == 0
    assert poll_delay_seconds(10_000, 2.0) <= POLL_MAX_INTERVAL_SECONDS + 2.0


def test_waits_and_transient_retries_share_one_backoff_curve(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(backoff.random, "uniform", lambda low, high: low)
    assert [backoff_delay_seconds(attempt, 0.2, 2.0) for attempt in range(1, 6)] == [
        0.2,
        0.4,
        0.8,
        1.6,
        2.0,
    ]
    assert [poll_delay_seconds(attempt, 3.0) for attempt in range(1, 6)] == [
        3.0,
        6.0,
        12.0,
        24.0,
        POLL_MAX_INTERVAL_SECONDS,
    ]
    assert backoff_delay_seconds(10_000, 0.2, 2.0) == 2.0


def test_custom_cap_bounds_the_delay(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(backoff.random, "uniform", lambda low, high: low)
    assert [
        poll_delay_seconds(attempt, 2.0, ARCHIVE_POLL_MAX_INTERVAL_SECONDS)
        for attempt in range(1, 6)
    ] == [2.0, 4.0, 8.0, 10.0, 10.0]
    assert poll_delay_seconds(5, 15.0, ARCHIVE_POLL_MAX_INTERVAL_SECONDS) == 15.0


def test_custom_cap_jitter_stays_within_one_interval():
    for _ in range(200):
        delay = poll_delay_seconds(50, 2.0, ARCHIVE_POLL_MAX_INTERVAL_SECONDS)
        assert ARCHIVE_POLL_MAX_INTERVAL_SECONDS <= delay <= ARCHIVE_POLL_MAX_INTERVAL_SECONDS + 2.0


def test_build_wait_backs_off(monkeypatch: pytest.MonkeyPatch):
    statuses = iter(["DEPLOYED"] + ["BUILDING"] * 8 + ["DEPLOYED"])
    sleeps: list[float] = []
    monkeypatch.setattr(
        ImageInstance, "_get_sandbox_status_sync", lambda self, name: next(statuses)
    )
    monkeypatch.setattr(image_module.time, "sleep", sleeps.append)
    monkeypatch.setattr(backoff.random, "uniform", lambda low, high: low)

    image = ImageInstance.from_registry("python:3.12-slim")
    assert image._wait_for_deployment_sync("build", timeout=900) == "DEPLOYED"

    assert sleeps[0] == 3.0
    assert sleeps == sorted(sleeps)
    assert sleeps[-1] == POLL_MAX_INTERVAL_SECONDS


def test_build_wait_keeps_first_interval_until_the_build_starts(monkeypatch: pytest.MonkeyPatch):
    statuses = iter(["DEPLOYED"] * 6 + ["BUILDING", "BUILDING", "DEPLOYED"])
    sleeps: list[float] = []
    monkeypatch.setattr(
        ImageInstance, "_get_sandbox_status_sync", lambda self, name: next(statuses)
    )
    monkeypatch.setattr(image_module.time, "sleep", sleeps.append)
    monkeypatch.setattr(backoff.random, "uniform", lambda low, high: low)

    image = ImageInstance.from_registry("python:3.12-slim")
    assert image._wait_for_deployment_sync("build", timeout=900) == "DEPLOYED"

    assert sleeps[:6] == [3.0] * 6
    assert sleeps[6:] == [3.0, 6.0]
