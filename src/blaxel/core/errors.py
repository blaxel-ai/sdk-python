"""Shared exceptions and the error shapes returned by Blaxel backends."""

import json
import math
import re
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import format_datetime, parsedate_to_datetime
from typing import Any, Literal, TypedDict, TypeGuard, TypeVar, Union, overload

import httpx

# Keep this list in sync with the TypeScript SDK. New backends may return other
# strings; BlaxelError.code deliberately accepts those as well as numeric codes.
BlaxelErrorCode = Literal[
    # Edge gateway
    "ROUTE_NOT_FOUND",
    "WORKLOAD_NOT_FOUND",
    "WORKSPACE_NOT_FOUND",
    "WORKLOAD_UNAVAILABLE",
    "WORKLOAD_FAILED",
    "WORKLOAD_DELETED",
    "ROUTING_UNAVAILABLE",
    "AUTHENTICATION_REQUIRED",
    "AUTHENTICATION_FAILED",
    "TOKEN_REVOKED",
    "FORBIDDEN",
    "BAD_REQUEST",
    "USAGE_LIMIT_EXCEEDED",
    # Edge firewall block, answered before the API reads the credential.
    "REQUEST_BLOCKED",
    # Reserved: defined by the gateway but not currently returned.
    "POLICY_VIOLATION",
    "UPSTREAM_CONNECT_FAILED",
    "UPSTREAM_CONNECT_TIMEOUT",
    "UPSTREAM_ERROR",
    "UPSTREAM_TIMEOUT",
    "GATEWAY_INTERNAL_ERROR",
    # Control-plane authentication
    "UNAUTHORIZED",
    "UNAUTHORIZED_WORKSPACE",
    "AUTHENTICATION_UNAVAILABLE",
    "WORKSPACE_REQUIRED",
    "WORKSPACE_ACCESS_DENIED",
    "DRIVE_ACCESS_TOKEN_REQUIRED",
    "RESOURCE_NOT_FOUND",
    # Limits: QUOTA_EXCEEDED and the plan, usage, fork and one-only limits are
    # not retryable; the rate limits, JOB_CAPACITY_EXCEEDED and
    # BUILD_QUEUE_FULL are.
    "REQUEST_EXCEEDS_LIMIT",
    "PLAN_LIMIT_REACHED",
    "ACCOUNT_SUSPENDED",
    "FORK_LIMIT_REACHED",
    "ONLY_ONE_ALLOWED",
    "JOB_CAPACITY_EXCEEDED",
    "REGION_RATE_LIMIT_EXCEEDED",
    "BUILD_QUEUE_FULL",
    # Sandbox creation and fork
    "READ_FAILED",
    "PARSE_FAILED",
    "VALIDATION_FAILED",
    "VALIDATION_ERROR",
    "INVALID_INPUT",
    "INVALID_IMAGE",
    "IMAGE_NOT_FOUND",
    "UPLOAD_NOT_SUPPORTED",
    "UNSUPPORTED_GENERATION",
    "KERNEL_GENERATION_MISMATCH",
    "INVALID_PORTS",
    "INVALID_REGION",
    "REGION_MISMATCH",
    "INVALID_VOLUME",
    "INVALID_VOLUME_COUNT",
    "INVALID_VOLUME_REGION",
    "VOLUME_ALREADY_ATTACHED",
    "VOLUME_PROVIDER_MISMATCH",
    "VOLUME_NOT_FOUND",
    "ACCOUNT_NOT_FOUND",
    "SANDBOX_ALREADY_EXISTS",
    "SANDBOX_DELETION_IN_PROGRESS",
    "SANDBOX_DELETED",
    "VOLUME_DELETED",
    "CREATION_TIMEOUT",
    "QUOTA_EXCEEDED",
    "RATE_LIMIT_EXCEEDED",
    "WORKSPACE_RATE_LIMIT_EXCEEDED",
    "SERVICE_UNAVAILABLE",
    "DATABASE_ERROR",
    "LOCK_ACQUISITION_FAILED",
    "VOLUME_LOOKUP_FAILED",
    "BUILD_TRIGGER_ERROR",
    "PRESIGNED_URL_ERROR",
    "UPLOAD_UNAVAILABLE",
    "DEPLOYMENT_FAILED",
    "CLUSTER_GATEWAY_ERROR",
    "LOCKDOWN_ERROR",
    "PROXY_CONFIG_ERROR",
    "VALIDATED_DATA_ERROR",
    "WORKSPACE_DATA_MISSING",
    "CALLBACK_SEND_FAILED",
    "FORK_FAILED",
    "HANDLER_ERROR",
    "INTERNAL_ERROR",
    "UNKNOWN_ERROR",
    "FEATURE_NOT_ENABLED",
]
BlaxelErrorCodeValue = Union[BlaxelErrorCode, str, int]


class _ApiErrorRequired(TypedDict):
    error: str
    code: int


class BlaxelApiErrorBody(_ApiErrorRequired, total=False):
    """Generic control-plane error with optional registered /v0 fields."""

    error_code: Union[BlaxelErrorCode, str]
    retryable: bool
    request_id: str


class _ActionErrorRequired(TypedDict):
    code: Union[BlaxelErrorCode, str]
    message: str
    status_code: int


class BlaxelActionErrorBody(_ActionErrorRequired, total=False):
    """Control-plane sandbox creation/fork error."""

    reason: str
    step: str
    workspace: str
    sandbox_name: str
    timestamp: str
    cause: str
    details: dict[str, Any]


class _PlatformErrorRequired(TypedDict):
    code: str
    message: str
    status: int


class _PlatformError(_PlatformErrorRequired, total=False):
    origin: Literal["platform"]
    retryable: bool
    dispatch_state: Literal["not_dispatched", "dispatched_unknown"]
    safe_to_retry_request: bool
    action: str
    do_not: str
    docs_url: str
    timestamp: str


class BlaxelPlatformErrorBody(TypedDict):
    """Error envelope returned by the edge gateway (and for revoked tokens)."""

    error: _PlatformError


class BlaxelSandboxApiErrorBody(TypedDict):
    """Sandbox API error (filesystem, process, etc.)."""

    error: str


_REQUEST_ID_HEADERS = ("x-cf-request-id", "x-amz-cf-id", "cf-ray")


def _read_header(headers: Mapping[str, str] | None, name: str) -> str | None:
    if headers is not None:
        for key, value in headers.items():
            if key.lower() == name and value:
                return value
    return None


def _decode_error_body(content: bytes) -> Any:
    try:
        return json.loads(content)
    except (UnicodeDecodeError, ValueError, RecursionError):
        return content.decode("utf-8", errors="replace")


def _response_snapshot(response: httpx.Response) -> httpx.Response:
    """Retain response diagnostics without retaining the authenticated request.

    Do not copy history, next_request, streams, or opaque transport extensions:
    they can point back to requests and their authorization headers. Content is
    already decoded, so restore the original headers only after construction to
    avoid decoding compressed content twice.
    """
    snapshot = httpx.Response(
        response.status_code,
        content=response.content,
        extensions={
            "reason_phrase": response.reason_phrase.encode("ascii", errors="replace"),
            "http_version": response.http_version.encode("ascii", errors="replace"),
        },
    )
    snapshot.headers = response.headers.copy()
    encoding = response.encoding
    if encoding is not None:
        snapshot.encoding = encoding
    return snapshot


def _body_sources(body: Any) -> tuple[dict[str, Any], ...]:
    """The body, its ``error`` envelope and its v1 ``details``, when they are objects."""
    if not isinstance(body, dict):
        return ()
    return tuple(
        source
        for source in (body, body.get("error"), body.get("details"))
        if isinstance(source, dict)
    )


def _body_code(body: Any, *, numeric: bool = False) -> BlaxelErrorCodeValue | None:
    if not isinstance(body, dict):
        return None
    # The registered string code comes first: v0 bodies keep the HTTP status
    # in ``code`` and send it as ``error_code``; v1 bodies keep their generic
    # name in ``code`` and send it as ``details.error_code``.
    for source in _body_sources(body):
        candidate = source.get("error_code")
        if isinstance(candidate, str) and candidate:
            return candidate
    # Otherwise the top-level code wins, just as it does in the TypeScript SDK.
    for source in (body, body.get("error")):
        if not isinstance(source, dict):
            continue
        candidate = source.get("code")
        if (isinstance(candidate, str) and candidate) or (
            numeric and isinstance(candidate, int) and not isinstance(candidate, bool)
        ):
            return candidate
    return None


def _body_metadata(body: Any) -> tuple[BlaxelErrorCodeValue | None, bool | None]:
    retryable = None
    if isinstance(body, dict):
        for source in (body.get("error"), body, body.get("details")):
            if isinstance(source, dict) and isinstance(source.get("retryable"), bool):
                retryable = source["retryable"]
                break
    return _body_code(body, numeric=True), retryable


def _body_text(body: Any, field: str) -> str | None:
    if isinstance(body, dict):
        for source in (body.get("error"), body, body.get("details")):
            if isinstance(source, dict):
                value = source.get(field)
                if isinstance(value, str):
                    return value
    return None


def _body_bool(body: Any, field: str) -> bool | None:
    for source in _body_sources(body):
        value = source.get(field)
        if isinstance(value, bool):
            return value
    return None


def _should_retry(headers: Mapping[str, str] | None) -> bool | None:
    """The server's X-Should-Retry decision, which wins over the body."""
    value = _read_header(headers, "x-should-retry")
    normalized = value.strip().lower() if value else ""
    return normalized == "true" if normalized in ("true", "false") else None


REQUEST_BLOCKED_CODE = "REQUEST_BLOCKED"
_RETRY_AFTER_KEYS = ("retry_after", "retryAfter", "retry_after_seconds")


def _retry_signal(headers: Mapping[str, str] | None, body: Any) -> bool | None:
    should_retry = _should_retry(headers)
    return should_retry if should_retry is not None else _body_metadata(body)[1]


def _retry_after_value(value: Any) -> str | None:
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


def _retry_after(headers: Mapping[str, str] | None, body: Any) -> str | None:
    value = _retry_after_value(_read_header(headers, "retry-after"))
    if value is not None or not isinstance(body, dict):
        return value
    for source in (body.get("error"), body, body.get("details")):
        if isinstance(source, dict):
            for key in _RETRY_AFTER_KEYS:
                value = _retry_after_value(source.get(key))
                if value is not None:
                    return value
    return None


def _retry_after_seconds(value: str | None) -> int | None:
    if value is None:
        return None
    if value.isdigit():
        return int(value)
    try:
        retry_at = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return max(0, math.ceil((retry_at - datetime.now(timezone.utc)).total_seconds()))


def _is_edge_block(body: Any, headers: Mapping[str, str] | None) -> bool:
    header = _read_header(headers, "x-blaxel-error-code")
    if header is not None and header.strip() == REQUEST_BLOCKED_CODE:
        return True
    if isinstance(body, str):
        return "request blocked" in body.lower()
    if not isinstance(body, dict):
        return False
    nested = body.get("error")
    sources = (body, nested) if isinstance(nested, dict) else (body,)
    return any(
        source.get(key) == REQUEST_BLOCKED_CODE
        for source in sources
        for key in ("error_code", "code")
    )


class BlaxelError(Exception):
    """Common base for Blaxel API errors, without wrapping network/validation failures.

    Existing subclasses keep their exception messages and legacy attributes.
    ``code`` may be a known code, a newer string, or a numeric HTTP status; a
    registered string code (``error_code``) wins over a numeric ``code``. A
    missing status/code/request ID/retry hint is represented by ``None``.
    ``retryable`` follows the server's ``X-Should-Retry`` header, then the
    body. ``request_id`` is the body's ``request_id`` (the ID the platform
    logs under) when sent, else the edge request ID header.
    ``safe_to_retry_request`` and ``dispatch_state`` (``not_dispatched`` or
    ``dispatched_unknown``) say whether the same request can be sent again.
    """

    status: int | None
    code: BlaxelErrorCodeValue | None
    message: str
    request_id: str | None
    retryable: bool | None
    safe_to_retry_request: bool | None
    dispatch_state: str | None
    action: str | None
    do_not: str | None
    docs_url: str | None
    origin: str | None
    timestamp: str | None
    feature: str | None
    body: Any
    response: httpx.Response | None

    def __init__(
        self,
        message: str,
        *,
        status: int | None = None,
        code: BlaxelErrorCodeValue | None = None,
        body: Any = None,
        response: httpx.Response | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        if response is not None:
            if status is None:
                status = response.status_code
            if body is None:
                body = _decode_error_body(response.content)
            headers = response.headers
        parsed_code = _body_metadata(body)[0]
        self.status = status
        self.code = code if code is not None else parsed_code
        if self.code is None:
            self.code = _read_header(headers, "x-blaxel-error-code")
        self.message = str(message)
        self.request_id = _body_text(body, "request_id") or next(
            (value for name in _REQUEST_ID_HEADERS if (value := _read_header(headers, name))),
            None,
        )
        self.retryable = _retry_signal(headers, body)
        self.safe_to_retry_request = _body_bool(body, "safe_to_retry_request")
        self.dispatch_state = _body_text(body, "dispatch_state")
        self.action = _body_text(body, "action")
        self.do_not = _body_text(body, "do_not")
        self.docs_url = _body_text(body, "docs_url")
        self.origin = _body_text(body, "origin")
        self.timestamp = _body_text(body, "timestamp")
        self.feature = _body_text(body, "feature")
        self.body = body
        self.response = _response_snapshot(response) if response is not None else None


ErrorT = TypeVar("ErrorT", bound=BlaxelError)


@overload
def is_blaxel_error(
    err: ErrorT,
    code: BlaxelErrorCodeValue | Sequence[BlaxelErrorCodeValue] | None = None,
) -> TypeGuard[ErrorT]: ...


@overload
def is_blaxel_error(
    err: object,
    code: BlaxelErrorCodeValue | Sequence[BlaxelErrorCodeValue] | None = None,
) -> TypeGuard[BlaxelError]: ...


def is_blaxel_error(
    err: object,
    code: BlaxelErrorCodeValue | Sequence[BlaxelErrorCodeValue] | None = None,
) -> TypeGuard[BlaxelError]:
    """Check for a BlaxelError, optionally matching one code or a sequence of codes."""
    if not isinstance(err, BlaxelError):
        return False
    if code is None:
        return True
    return err.code == code if isinstance(code, str | int) else err.code in code


FEATURE_NOT_ENABLED = "FEATURE_NOT_ENABLED"


def is_feature_not_enabled_error(err: object, feature: str | None = None) -> TypeGuard[BlaxelError]:
    if not isinstance(err, BlaxelError):
        return False
    headers = err.response.headers if err.response is not None else None
    codes = (
        err.code,
        _body_text(err.body, "code"),
        _body_text(err.body, "error_code"),
        _read_header(headers, "x-blaxel-error-code"),
    )
    if FEATURE_NOT_ENABLED not in codes:
        return False
    return feature is None or err.feature == feature


def _error_status_code(error: Any) -> int | None:
    """HTTP status of a modeled ``Error`` returned by the generated client.

    The control plane now sends ``code`` as a string error code (for example
    ``"RESOURCE_NOT_FOUND"``) on some errors and as the HTTP status on others,
    so prefer an integer ``code`` and otherwise read the retained response.
    """
    code = getattr(error, "code", None)
    if isinstance(code, int) and not isinstance(code, bool):
        return code
    response = getattr(error, "_response", None)
    return response.status_code if isinstance(response, httpx.Response) else None


class _APIError(BlaxelError):
    """Shared implementation for resource wrappers, retaining their old constructors."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        code: BlaxelErrorCodeValue | None = None,
        *,
        error: Any = None,
        body: Any = None,
        response: httpx.Response | None = None,
    ) -> None:
        if error is not None:
            response = response if response is not None else getattr(error, "_response", None)
            if body is None and response is None:
                body = error.to_dict()
        super().__init__(message, status=status_code, code=code, body=body, response=response)
        self.status_code = status_code
        # This field already existed on resource wrappers, including None.
        # Wire metadata must not replace the caller's legacy value.
        self.code = code

    @classmethod
    def _from_error(cls: type["APIErrorT"], error: Any) -> "APIErrorT":
        """Build the error from an ``Error`` model the generated client returned.

        ``code`` holds the HTTP status on most /v0 bodies, so the registered code
        is ``error_code`` when the API sends one. An edge block (REQUEST_BLOCKED)
        puts its details in an ``error`` object; older bodies only have the
        message in ``error``, kept as the code.
        """
        nested = error.error if isinstance(error.error, dict) else {}
        legacy = error.error if isinstance(error.error, str) else None
        status_code = _error_status_code(error)
        if status_code is None and isinstance(nested.get("status"), int):
            status_code = nested["status"]
        message = error.message if isinstance(error.message, str) and error.message else None
        if message is None:
            message = nested.get("message") if isinstance(nested.get("message"), str) else legacy
        code = _body_code(error.to_dict()) or legacy or None
        return cls(message or "", status_code=status_code, code=code, error=error)

    @classmethod
    def _from_status(cls: type["APIErrorT"], exc: BlaxelError) -> "APIErrorT":
        """Build the error from the client's ``UnexpectedStatus``, keeping the API's message."""
        body = exc.body
        legacy = body.get("error") if isinstance(body, dict) else None
        legacy = legacy if isinstance(legacy, str) and legacy else None
        message = _body_text(body, "message") or legacy or str(exc)
        return cls(
            message,
            status_code=exc.status,
            code=_body_code(body) or legacy,
            body=body,
            response=exc.response,
        )

    @classmethod
    @contextmanager
    def _raised_for_status(cls) -> Iterator[None]:
        """Re-raise the client's ``UnexpectedStatus`` as this error, chained to it.

        A 429 keeps its ``RateLimitError`` or ``QuotaExceededError`` (both
        ``BlaxelError``), so ``except RateLimitError`` retry loops still match.
        """
        from .client.errors import QuotaExceededError, RateLimitError, UnexpectedStatus

        try:
            yield
        except (RateLimitError, QuotaExceededError):
            raise
        except UnexpectedStatus as exc:
            raise cls._from_status(exc) from exc


APIErrorT = TypeVar("APIErrorT", bound=_APIError)


__all__ = [
    "BlaxelError",
    "BlaxelErrorCode",
    "BlaxelErrorCodeValue",
    "BlaxelApiErrorBody",
    "BlaxelActionErrorBody",
    "BlaxelPlatformErrorBody",
    "BlaxelSandboxApiErrorBody",
    "is_blaxel_error",
    "is_feature_not_enabled_error",
]
