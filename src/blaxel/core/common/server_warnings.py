"""
Surface ``Warning: 299 - "<text>"`` headers (RFC 7234) sent by the Blaxel API.

The server uses them for notices users must see, such as an SDK version that is
about to stop working. Each distinct text is reported once per process through
``warnings.warn`` with ``BlaxelServerWarning``, so users can filter or silence it.
"""

import re
import threading
import warnings
from typing import Iterable, List

import httpx

_WARNING_VALUE = re.compile(r'(\d{3})\s+(\S+)\s+"((?:[^"\\]|\\.)*)"(?:\s+"[^"\\]*")?')
_seen: set[str] = set()
_seen_lock = threading.Lock()


class BlaxelServerWarning(UserWarning):
    """A notice sent by the Blaxel API in a ``Warning: 299`` response header."""


def _split_outside_quotes(value: str) -> List[str]:
    parts, current, in_quotes, escaped = [], [], False, False
    for ch in value:
        if escaped:
            escaped = False
        elif ch == "\\" and in_quotes:
            escaped = True
        elif ch == '"':
            in_quotes = not in_quotes
        elif ch == "," and not in_quotes:
            parts.append("".join(current))
            current = []
            continue
        current.append(ch)
    parts.append("".join(current))
    return parts


def parse_server_warnings(header_values: Iterable[str]) -> List[str]:
    """Return the texts of well-formed ``299`` warnings, in order. Others are ignored."""
    texts = []
    for value in header_values:
        for part in _split_outside_quotes(value):
            m = _WARNING_VALUE.fullmatch(part.strip())
            if not m or m.group(1) != "299":
                continue
            text = re.sub(r"\\(.)", r"\1", m.group(3))
            if text and all(" " <= ch <= "~" for ch in text):
                texts.append(text)
    return texts


def report_server_warnings(header_values: Iterable[str]) -> None:
    """Warn once per process for each new ``299`` warning text."""
    for text in parse_server_warnings(header_values):
        with _seen_lock:
            if text in _seen:
                continue
            _seen.add(text)
        warnings.warn(text, BlaxelServerWarning, stacklevel=2)


def report_response_warnings(response: httpx.Response) -> None:
    report_server_warnings(response.headers.get_list("warning"))


async def report_response_warnings_async(response: httpx.Response) -> None:
    report_response_warnings(response)
