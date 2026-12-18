"""Contains shared error types that can be raised from API functions."""

import json
import re
from http import HTTPStatus
from typing import Any, Callable, Mapping, TypeVar

import httpx

from blaxel.core.errors import (
    BlaxelError,
    _decode_error_body,
    _response_snapshot,
    _retry_after,
    _retry_signal,
)

_MAX_JSON_INSPECTION_BYTES = 64 * 1024
_STABLE_CODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]{1,127}$")
_MAX_REASON_CHARS = 300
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


def _extract_error_code(content: bytes) -> str | None:
    parsed = _json_body(content)
    if parsed is None:
        return None

    nested_error = parsed.get("error")
    sources = [nested_error, parsed] if isinstance(nested_error, dict) else [parsed]
    details = parsed.get("details")
    if isinstance(details, dict):
        # v1 bodies carry the registered code and retry fields in details.
        sources.append(details)

    # error_code first, in any source: v0 bodies keep the HTTP status in code,
    # v1 bodies a generic name.
    for key in ("error_code", "code", "type"):
        for source in sources:
            candidate = source.get(key) if isinstance(source, dict) else None
            if isinstance(candidate, str) and _STABLE_CODE_PATTERN.fullmatch(candidate):
                return candidate
    return None


def _api_reason(content: bytes) -> str | None:
    """The API's own explanation, from its message fields only, on one bounded line.

    Other body fields (IDs, tokens, paths) stay out of the exception text; the
    full body remains available on ``content`` and ``body``.
    """
    parsed = _json_body(content)
    if parsed is None:
        return None
    nested_error = parsed.get("error")
    candidates = [
        nested_error.get("message") if isinstance(nested_error, dict) else nested_error,
        parsed.get("message"),
    ]
    details = parsed.get("details")
    if isinstance(details, dict):
        candidates.append(details.get("message"))
    for candidate in candidates:
        if isinstance(candidate, str) and (reason := " ".join(candidate.split())):
            if len(reason) > _MAX_REASON_CHARS:
                return reason[: _MAX_REASON_CHARS - 3] + "..."
            return reason
    return None


def _status_message(prefix: str, content: bytes) -> str:
    """``prefix``, then the body's registered error code and the API's reason when sent."""
    code = _extract_error_code(content)
    message = f"{prefix} {code}" if code else prefix
    reason = _api_reason(content)
    return f"{message}: {reason}" if reason else message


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


def parse_error(
    response: httpx.Response, from_dict: Callable[[Any], _ParsedError | None]
) -> _ParsedError:
    """Modeled error of a declared error status.

    A body that does not parse into the model (non-JSON, missing required
    fields, or an empty object, which ``from_dict`` turns into ``None``)
    raises the typed error for the status, so an error is never returned as
    ``None``.
    """
    body = error_json(response)
    try:
        parsed = from_dict(body)
    except (KeyError, TypeError, ValueError, AttributeError):
        parsed = None
    if parsed is None:
        raise from_response(
            response.status_code, response.content, response.headers, response=response
        )
    return parsed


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
            _status_message(f"Unexpected HTTP status {status_code}", content),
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
        self.error_code = _extract_error_code(content)
        if self.code is None:
            self.code = self.error_code
        inspected = _json_body(content)
        self.retryable = _retry_signal(headers, inspected)
        self.retry_after = _retry_after(headers, inspected)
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
        self.message = _status_message(f"HTTP {status_code} {status_name}", content)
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
    the quota is raised. ``retryable`` is False unless the server says to retry.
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
        signal = _retry_signal(headers, _json_body(content))
        self.retryable = signal if signal is not None else False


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
        if _extract_error_code(content) == "QUOTA_EXCEEDED":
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
