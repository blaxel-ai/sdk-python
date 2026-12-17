"""Process output ranges, shared by the async and sync sandbox process clients."""

from dataclasses import dataclass
from typing import Literal

import httpx

from .client.models import ProcessResponse

ProcessOutputStream = Literal["stdout", "stderr"]

# The sandbox API prefixes an output tail with this line when it dropped the
# head of the output (process responses inline the last 64 KB of each stream).
TRUNCATION_MARKER = "[... truncated, see the process log file for the full output ...]\n"


@dataclass
class ProcessOutputRange:
    """A byte range of one output stream of a process, from ``read_output``.

    Attributes:
        data: The raw bytes of the range; ``data.decode()`` for text.
        offset: Absolute offset of the first byte of ``data``: the number of
            bytes the stream produced before it.
        size: How many bytes the stream had produced when the range was read.
        retained_offset: The first offset the sandbox still holds; earlier
            output was released (each stream keeps its last 32 MB at most).
        truncated: True when the requested offset had been released, so
            ``offset`` is later than asked.
        status: The process status when the range was read. Once it is not
            ``"running"``, ``size`` is final.
    """

    data: bytes
    offset: int
    size: int
    retained_offset: int
    truncated: bool
    status: str


def output_range_params(
    stream: ProcessOutputStream, offset: int | None, limit: int | None
) -> dict[str, str | int]:
    if stream not in ("stdout", "stderr"):
        raise ValueError("stream must be 'stdout' or 'stderr'")
    if (offset is not None and offset < 0) or (limit is not None and limit < 0):
        raise ValueError("offset and limit must be non-negative")
    params: dict[str, str | int] = {"stream": stream}
    if offset is not None:
        params["offset"] = offset
    if limit is not None:
        params["limit"] = limit
    return params


def output_range_from_response(response: httpx.Response, data: bytes) -> ProcessOutputRange:
    def header(name: str) -> int:
        return int(response.headers.get(name) or 0)

    return ProcessOutputRange(
        data=data,
        offset=header("X-Log-Offset"),
        size=header("X-Log-Size"),
        retained_offset=header("X-Log-Retained-Offset"),
        truncated=response.headers.get("X-Log-Truncated") == "true",
        status=response.headers.get("X-Process-Status") or "",
    )


def output_text(output_range: ProcessOutputRange) -> str:
    """The range as text, marked like the sandbox's own tails when its head was released."""
    text = output_range.data.decode("utf-8", errors="replace")
    return TRUNCATION_MARKER + text if output_range.retained_offset > 0 else text


def is_truncated(output: str | None) -> bool:
    return isinstance(output, str) and output.startswith(TRUNCATION_MARKER)


def needs_whole_output(result: ProcessResponse) -> bool:
    return is_truncated(getattr(result, "stdout", None)) or is_truncated(
        getattr(result, "stderr", None)
    )


def range_request_header(offset: int | None, length: int | None) -> dict[str, str]:
    """The Range header for a file read of ``length`` bytes from ``offset``."""
    if (offset is not None and offset < 0) or (length is not None and length < 0):
        raise ValueError("offset and length must be non-negative")
    if offset is None and length is None:
        return {}
    start = offset or 0
    end = "" if length is None else str(start + length - 1)
    return {"Range": f"bytes={start}-{end}"}
