"""Contains shared error types that can be raised from API functions."""

import json
import re
from datetime import timezone
from email.utils import format_datetime, parsedate_to_datetime
from http import HTTPStatus
from typing import Any, Callable, Mapping, TypeVar

import httpx

from blaxel.core.errors import BlaxelError, _decode_error_body, _response_snapshot

_MAX_JSON_INSPECTION_BYTES = 64 * 1024
_STABLE_CODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]{1,127}$")
_ParsedError = TypeVar("_ParsedError")


def _json_body(content: bytes) -> dict[str, Any] | None:
    if not content or len(content) > _MAX_JSON_INSPECTION_BYTES:
        return None
    try:
        value = json.loads(content)
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _safe_body_preview(content: bytes) -> str:
    if not content:
        return "<empty body>"
    return f"<response body: {len(content)} bytes>"


def _safe_retry_after_value(value: Any) -> str | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and 0 <= value <= 9_999_999_999:
        return str(value)
    if not isinstance(value, str):
        return None

    value = value.strip()
    if re.fullmatch(r"[0-9]{1,10}", value):
        return value
    try:
        retry_at = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if retry_at is None or retry_at.tzinfo is None:
        return None
    return format_datetime(retry_at.astimezone(timezone.utc), usegmt=True)


def _extract_error_metadata(
    content: bytes,
) -> tuple[str | None, bool | None, str | None]:
    parsed = _json_body(content)
    if parsed is None:
        return None, None, None

    nested_error = parsed.get("error")
    sources = [nested_error, parsed] if isinstance(nested_error, dict) else [parsed]
    details = parsed.get("details")
    if isinstance(details, dict):
        # v1 bodies carry the registered code and retry fields in details.
        sources.append(details)

    error_code: str | None = None
    retryable: bool | None = None
    retry_after: str | None = None
    # error_code first, in any source: v0 bodies keep the HTTP status in code,
    # v1 bodies a generic name.
    for key in ("error_code", "code", "type"):
        for source in sources:
            candidate = source.get(key) if isinstance(source, dict) else None
            if isinstance(candidate, str) and _STABLE_CODE_PATTERN.fullmatch(candidate):
                error_code = candidate
                break
        if error_code is not None:
            break
    for source in sources:
        if not isinstance(source, dict):
            continue
        candidate_retryable = source.get("retryable")
        if retryable is None and isinstance(candidate_retryable, bool):
            retryable = candidate_retryable
        if retry_after is None:
            for key in ("retry_after", "retryAfter", "retry_after_seconds"):
                retry_after = _safe_retry_after_value(source.get(key))
                if retry_after is not None:
                    break

    return error_code, retryable, retry_after


def _retry_after_header(headers: Mapping[str, str] | None) -> str | None:
    if headers is None:
        return None
    for key, value in headers.items():
        if isinstance(key, str) and key.lower() == "retry-after":
            return _safe_retry_after_value(value)
    return None


def _should_retry_header(headers: Mapping[str, str] | None) -> bool | None:
    """The server's X-Should-Retry decision, which wins over the body and the status."""
    if headers is None:
        return None
    for key, value in headers.items():
        if isinstance(key, str) and key.lower() == "x-should-retry":
            normalized = str(value).strip().lower()
            if normalized in ("true", "false"):
                return normalized == "true"
    return None


def retain_response(parsed: Any, response: httpx.Response) -> None:
    """Keep modeled error return values unchanged, but retain their HTTP metadata."""
    if hasattr(parsed, "_response"):
        parsed._response = _response_snapshot(response)


def error_json(response: httpx.Response) -> Any:
    """JSON body of a modeled error status.

    An empty or non-JSON body (for example a 403 sent before the API could
    answer) raises the typed error for the status instead of JSONDecodeError.
    """
    if response.content:
        try:
            return response.json()
        except (UnicodeDecodeError, ValueError):
            pass
    raise from_response(response.status_code, response.content, response.headers, response=response)


def parse_error(response: httpx.Response, from_dict: Callable[[Any], _ParsedError]) -> _ParsedError:
    body = error_json(response)
    try:
        return from_dict(body)
    except (KeyError, TypeError, ValueError, AttributeError):
        raise from_response(
            response.status_code, response.content, response.headers, response=response
        ) from None


class UnexpectedStatus(BlaxelError):
    """Raised when an API returns a status absent from its OpenAPI contract."""

    def __init__(
        self,
        status_code: int,
        content: bytes,
        headers: Mapping[str, str] | None = None,
        *,
        response: httpx.Response | None = None,
    ):
        self.status_code = status_code
        self.content = content
        self.body_preview = _safe_body_preview(content)

        super().__init__(
            f"Unexpected HTTP status {status_code}",
            status=status_code,
            body=_decode_error_body(content),
            response=response,
            headers=headers,
        )


class APIStatusError(UnexpectedStatus):
    """Base class for typed HTTP status errors not modeled by an endpoint."""

    def __init__(
        self,
        status_code: int,
        content: bytes,
        headers: Mapping[str, str] | None = None,
        *,
        response: httpx.Response | None = None,
    ):
        super().__init__(status_code, content, headers, response=response)
        self.error_code, legacy_retryable, body_retry_after = _extract_error_metadata(content)
        if self.code is None:
            self.code = self.error_code
        header_retry = _should_retry_header(headers)
        self.retryable = header_retry if header_retry is not None else legacy_retryable
        self.retry_after = _retry_after_header(headers) or body_retry_after
        self.retry_after_seconds = (
            int(self.retry_after)
            if self.retry_after is not None and self.retry_after.isdigit()
            else None
        )
        if self.retryable is None and self.retry_after is not None:
            self.retryable = True

        try:
            status_name = HTTPStatus(status_code).phrase
        except ValueError:
            status_name = "HTTP error"
        self.message = f"HTTP {status_code} {status_name}"
        Exception.__init__(self, self.message)


class ConflictError(APIStatusError):
    """Raised for an undocumented HTTP 409 conflict response."""


class RateLimitError(APIStatusError):
    """Raised for an undocumented HTTP 429 rate-limit response.

    ``retryable`` and ``retry_after_seconds`` say whether and when to retry. An
    HTTP 429 with code QUOTA_EXCEEDED raises QuotaExceededError instead.
    """


class QuotaExceededError(APIStatusError):
    """Raised for an HTTP 429 with code QUOTA_EXCEEDED: a quota is used up.

    Not a RateLimitError, because retrying does not help until usage drops or
    the quota is raised. ``retryable`` is always False.
    """

    def __init__(
        self,
        status_code: int,
        content: bytes,
        headers: Mapping[str, str] | None = None,
        *,
        response: httpx.Response | None = None,
    ):
        super().__init__(status_code, content, headers, response=response)
        self.retryable = False


def from_response(
    status_code: int,
    content: bytes,
    headers: Mapping[str, str] | None = None,
    *,
    response: httpx.Response | None = None,
) -> UnexpectedStatus:
    """Build the most specific safe error for an undocumented response."""
    if status_code == HTTPStatus.CONFLICT:
        return ConflictError(status_code, content, headers, response=response)
    if status_code == HTTPStatus.TOO_MANY_REQUESTS:
        if _extract_error_metadata(content)[0] == "QUOTA_EXCEEDED":
            return QuotaExceededError(status_code, content, headers, response=response)
        return RateLimitError(status_code, content, headers, response=response)
    return UnexpectedStatus(status_code, content, headers, response=response)


__all__ = [
    "APIStatusError",
    "ConflictError",
    "QuotaExceededError",
    "RateLimitError",
    "UnexpectedStatus",
    "from_response",
]
