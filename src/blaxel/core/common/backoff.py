import random

POLL_MAX_INTERVAL_SECONDS = 30.0
ARCHIVE_POLL_MAX_INTERVAL_SECONDS = 10.0
_MAX_EXPONENT = 64


def backoff_delay_seconds(
    attempt: int,
    base_delay_seconds: float,
    max_delay_seconds: float,
) -> float:
    if base_delay_seconds <= 0 or max_delay_seconds <= 0:
        return 0.0
    exponent = min(max(attempt - 1, 0), _MAX_EXPONENT)
    capped = min(base_delay_seconds * 2**exponent, max_delay_seconds)
    return capped + random.uniform(0, base_delay_seconds)


def poll_delay_seconds(
    reads_since_start: int,
    interval_seconds: float,
    max_interval_seconds: float = POLL_MAX_INTERVAL_SECONDS,
) -> float:
    if reads_since_start < 1:
        return interval_seconds
    return backoff_delay_seconds(
        reads_since_start, interval_seconds, max(interval_seconds, max_interval_seconds)
    )
