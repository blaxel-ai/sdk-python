"""Process output ranges and file range reads, shared by the async and sync sandbox clients."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Literal
from urllib.parse import quote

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


def file_url_path(path: str) -> str:
    """A sandbox file path as a URL path: ``#``, ``?`` and ``%`` stay part of the name."""
    return "/filesystem/" + quote(path, safe="/")


def open_partial_file(path: Path) -> BinaryIO:
    """Create a download's temporary file readable by its owner only.

    The final mode is applied once the download is complete, so a private
    file is never readable by others while it is being written.
    """
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    return os.fdopen(fd, "wb")


class RangeTrim:
    """Cuts a response down to the byte range a file read asked for.

    A sandbox answers a Range request with 206 and just those bytes. A server
    or proxy that ignores the header answers 200 with the whole file: skip to
    ``offset`` and stop after ``length`` bytes locally, so a resumed read never
    appends the file again from its start.
    """

    def __init__(self, offset: int | None, length: int | None, status_code: int):
        whole_file = status_code != 206
        self.skip = (offset or 0) if whole_file else 0
        self.remaining = length if whole_file else None

    @property
    def done(self) -> bool:
        return self.remaining == 0

    def __call__(self, chunk: bytes) -> bytes:
        if self.skip:
            if len(chunk) <= self.skip:
                self.skip -= len(chunk)
                return b""
            chunk = chunk[self.skip :]
            self.skip = 0
        if self.remaining is not None:
            chunk = chunk[: self.remaining]
            self.remaining -= len(chunk)
        return chunk


def is_directory_listing(response: httpx.Response) -> bool:
    """A directory answers a file read with its JSON listing, whatever Accept asks.

    A file download always carries Content-Disposition; a listing never does.
    """
    return (
        response.status_code == 200
        and "content-disposition" not in response.headers
        and response.headers.get("content-type", "").startswith("application/json")
    )
