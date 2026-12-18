"""Compatibility and metadata tests for the shared public API error contract."""

import gzip
from typing import get_args
from unittest.mock import patch

import httpx
import pytest

from blaxel.core import (
    ApplicationAPIError,
    BlaxelApiErrorBody,
    BlaxelError,
    BlaxelErrorCode,
    DriveAPIError,
    ResponseError,
    SandboxAPIError,
    SandboxCreationTimeoutError,
    SandboxInstance,
    SnapshotAPIError,
    SyncSandboxInstance,
    VolumeAPIError,
    is_blaxel_error,
    is_feature_not_enabled_error,
)
from blaxel.core.client import errors
from blaxel.core.client.api.compute import create_sandbox, get_sandbox
from blaxel.core.client.api.images import get_image
from blaxel.core.client.client import Client
from blaxel.core.client.models.error import Error
from blaxel.core.client.models.sandbox_error import SandboxError
from blaxel.core.sandbox.client import errors as sandbox_errors
from blaxel.core.sandbox.client.api.process import get_process_identifier
from blaxel.core.sandbox.client.client import Client as SandboxClient
from blaxel.core.sandbox.client.models.error_response import ErrorResponse

GENERIC = {"code": 404, "error": "Sandbox not found"}
ACTION = {
    "code": "SANDBOX_ALREADY_EXISTS",
    "message": "Sandbox sbx already exists",
    "status_code": 409,
    "reason": "CREATION_IN_PROGRESS",
}
PLATFORM = {
    "error": {
        "code": "WORKLOAD_UNAVAILABLE",
        "message": "The workload is not available.",
        "status": 404,
        "retryable": True,
        "origin": "platform",
        "action": "Retry after the workload becomes available.",
        "do_not": "Do not recreate the workload.",
        "docs_url": "https://docs.blaxel.ai/troubleshooting/error-codes",
        "timestamp": "2026-04-23T14:49:43+00:00",
    }
}
CONFIG = {"name": "sbx", "region": "us-pdx-1"}


def assert_response_snapshot(snapshot: httpx.Response | None, original: httpx.Response) -> None:
    assert snapshot is not None
    assert snapshot is not original
    assert snapshot.status_code == original.status_code
    assert snapshot.headers == original.headers
    assert snapshot.content == original.content
    assert snapshot.reason_phrase == original.reason_phrase
    assert snapshot.http_version == original.http_version
    assert snapshot.history == []
    assert snapshot.next_request is None
    assert "network_stream" not in snapshot.extensions
    assert "trace" not in snapshot.extensions
    with pytest.raises(RuntimeError, match="request"):
        _ = snapshot.request


def authenticated_response() -> httpx.Response:
    request = httpx.Request(
        "POST",
        "https://api.test/resource",
        headers={
            "x-blaxel-authorization": "private-blaxel-token",
            "Authorization": "Bearer private-token",
            "Cookie": "private-cookie",
        },
    )
    response = httpx.Response(
        404,
        json=GENERIC,
        headers={"X-Cf-Request-Id": "safe-request-id"},
        request=request,
        extensions={"network_stream": request, "trace": request},
    )
    response.history = [httpx.Response(307, request=request)]
    response.next_request = request
    return response


@pytest.mark.parametrize(
    "body,code,retryable",
    [
        (GENERIC, 404, None),
        (ACTION, "SANDBOX_ALREADY_EXISTS", None),
        (PLATFORM, "WORKLOAD_UNAVAILABLE", True),
    ],
)
def test_three_wire_shapes(body, code, retryable):
    response = httpx.Response(404, json=body, headers={"X-Cf-Request-Id": "req-1"})
    error = BlaxelError("unchanged message", response=response)
    assert error.status == 404
    assert error.code == code
    assert error.retryable is retryable
    assert error.request_id == "req-1"
    assert error.message == str(error) == "unchanged message"
    assert error.body == body
    assert_response_snapshot(error.response, response)


@pytest.mark.parametrize(
    "headers,expected",
    [
        ({"X-Cf-Request-Id": "cf", "X-Amz-Cf-Id": "amz", "CF-Ray": "ray"}, "cf"),
        ({"X-Amz-Cf-Id": "amz", "CF-Ray": "ray"}, "amz"),
        ({"CF-Ray": "ray"}, "ray"),
        ({"X-Cf-Request-Id": "", "CF-Ray": "ray"}, "ray"),
        ({}, None),
    ],
)
def test_header_fallback_and_request_id_precedence(headers, expected):
    error = BlaxelError(
        "denied",
        response=httpx.Response(
            401,
            json={"error": "denied"},
            headers={**headers, "X-Blaxel-Error-Code": "TOKEN_REVOKED"},
        ),
    )
    assert error.code == "TOKEN_REVOKED"
    assert error.request_id == expected


def test_explicit_values_and_top_level_body_code_win():
    response = httpx.Response(503, headers={"X-Blaxel-Error-Code": "TOKEN_REVOKED"})
    error = BlaxelError("x", status=400, code="INVALID_IMAGE", body=PLATFORM, response=response)
    assert error.status == 400
    assert error.code == "INVALID_IMAGE"
    assert error.retryable is True
    assert BlaxelError("x", body={"code": 409, **PLATFORM}).code == 409


@pytest.mark.parametrize(
    "body", [None, [], "text", {"code": True}, {"code": ""}, {"error": {"retryable": "true"}}]
)
def test_missing_or_malformed_metadata(body):
    error = BlaxelError("x", body=body)
    assert error.status is None
    assert error.code is None
    assert error.retryable is None
    assert error.request_id is None
    assert error.response is None


@pytest.mark.parametrize("factory", [BlaxelError, ResponseError, sandbox_errors.UnexpectedStatus])
def test_documented_platform_guidance(factory):
    response = httpx.Response(404, json=PLATFORM)
    if factory is BlaxelError:
        error = factory("legacy message", response=response)
    elif factory is ResponseError:
        error = factory(response)
    else:
        error = factory(404, response.content, response.headers, response=response)
    for field in ("action", "do_not", "docs_url", "origin", "timestamp"):
        assert getattr(error, field) == PLATFORM["error"][field]
    assert error.retryable is True
    assert error.body == PLATFORM


@pytest.mark.parametrize("field", ["action", "do_not", "docs_url", "origin", "timestamp"])
def test_guidance_prefers_nested_text_and_falls_back_to_top_level(field):
    assert getattr(BlaxelError("x"), field) is None
    for malformed in (None, False, 12, [], {}):
        assert getattr(BlaxelError("x", body={"error": {field: malformed}}), field) is None
        body = {field: "top-level", "error": {field: malformed}}
        assert getattr(BlaxelError("x", body=body), field) == "top-level"
    body = {field: "top-level", "error": {field: "nested"}}
    assert getattr(BlaxelError("x", body=body), field) == "nested"
    assert getattr(BlaxelError("x", body={"error": {field: ""}}), field) == ""


def test_unknown_codes_and_predicate():
    error = BlaxelError("x", body={"code": "future-code"})
    assert is_blaxel_error(error)
    assert is_blaxel_error(error, "future-code")
    assert is_blaxel_error(error, ["INVALID_IMAGE", "future-code"])
    assert not is_blaxel_error(error, "INVALID_IMAGE")
    assert not is_blaxel_error(error, [])
    assert is_blaxel_error(BlaxelError("x", body=GENERIC), 404)
    assert not is_blaxel_error(BlaxelError("x", body=GENERIC), "404")
    for other in (None, "x", ValueError("x"), {"code": "future-code"}):
        assert not is_blaxel_error(other)


@pytest.mark.parametrize(
    "cls", [SandboxAPIError, DriveAPIError, VolumeAPIError, SnapshotAPIError, ApplicationAPIError]
)
def test_resource_error_legacy_constructor_and_fields(cls):
    error = cls("old message", 404, "old error text")
    assert error.status == error.status_code == 404
    assert error.code == "old error text"
    assert error.message == str(error) == "old message"
    assert error.args == ("old message",)
    assert isinstance(error, BlaxelError)


@pytest.mark.parametrize(
    "cls", [SandboxAPIError, DriveAPIError, VolumeAPIError, SnapshotAPIError, ApplicationAPIError]
)
def test_resource_error_keeps_raw_body_headers_and_legacy_code(cls):
    response = httpx.Response(404, json=GENERIC, headers={"X-Amz-Cf-Id": "req-2"})
    parsed = Error.from_dict(GENERIC)
    assert parsed is not None
    errors.retain_response(parsed, response)
    error = cls("old message", 404, parsed.error, error=parsed)
    assert error.code == "Sandbox not found"  # compatibility, not numeric 404
    assert error.body == GENERIC
    assert_response_snapshot(error.response, response)
    assert error.request_id == "req-2"
    assert parsed.to_dict() == GENERIC
    assert "_response" not in repr(parsed)
    assert parsed == Error.from_dict(GENERIC)


@pytest.mark.parametrize(
    "cls", [SandboxAPIError, DriveAPIError, VolumeAPIError, SnapshotAPIError, ApplicationAPIError]
)
@pytest.mark.parametrize("source", ["body", "response", "header"])
def test_new_metadata_does_not_replace_legacy_none_code(cls, source):
    if source == "body":
        error = cls("failed", body=PLATFORM)
    else:
        response = httpx.Response(
            503,
            json=PLATFORM if source == "response" else {"error": "failed"},
            headers={"X-Blaxel-Error-Code": "WORKLOAD_UNAVAILABLE"},
        )
        error = cls("failed", response=response)
    assert error.code is None
    assert error.status_code is None
    assert error.args == ("failed",)
    assert error.body is not None


def test_missing_legacy_status_code_is_not_replaced_by_http_status():
    response = httpx.Response(404, json={"error": "missing"})
    parsed = Error.from_dict({"error": "missing"})
    assert parsed is not None
    errors.retain_response(parsed, response)
    error = SandboxAPIError("missing", error=parsed)
    assert error.status_code is None
    assert error.status == 404


def test_legacy_wrapper_keeps_unvalidated_generic_model_fields():
    # The old generated generic model does not validate the error field. Keep
    # its legacy wrapper fields/args intact rather than normalize them here.
    parsed = Error.from_dict(PLATFORM)
    assert parsed is not None
    response = httpx.Response(404, json=PLATFORM)
    errors.retain_response(parsed, response)
    error = SandboxAPIError(parsed.error, code=parsed.error, error=parsed)
    assert error.code is parsed.error
    assert error.args == (parsed.error,)
    assert error.message == str(error)
    assert error.body == PLATFORM
    assert error.status == 404


def test_response_error_preserves_data_message_and_unmodified_body():
    response = httpx.Response(404, json=PLATFORM, headers={"CF-Ray": "ray"})
    error = ResponseError(response)
    assert isinstance(error, BlaxelError)
    assert is_blaxel_error(error, "WORKLOAD_UNAVAILABLE")
    assert error.retryable is True
    assert error.request_id == "ray"
    assert error.body == PLATFORM
    assert "statusText" not in error.body
    assert error.data == {**PLATFORM, "status": 404, "statusText": "Not Found"}
    assert str(error) == str(error.data)
    assert error.message == str(error)
    assert error.error is None
    assert error.response is response


@pytest.mark.parametrize(
    "content,expected_body",
    [
        (b"upstream connect error", "upstream connect error"),
        (b"", ""),
    ],
)
def test_response_error_non_object_body(content, expected_body):
    error = ResponseError(httpx.Response(502, content=content))
    assert error.body == expected_body
    assert error.status == 502
    assert error.code is None


@pytest.mark.parametrize("module", [errors, sandbox_errors])
@pytest.mark.parametrize(
    "status,cls_name", [(409, "ConflictError"), (429, "RateLimitError"), (418, "UnexpectedStatus")]
)
def test_generated_status_errors_show_api_reason_and_gain_metadata(module, status, cls_name):
    response = httpx.Response(status, json=PLATFORM, headers={"X-Cf-Request-Id": "safe-id"})
    error = module.from_response(status, response.content, response.headers, response=response)
    assert isinstance(error, getattr(module, cls_name))
    assert isinstance(error, module.UnexpectedStatus)
    assert is_blaxel_error(error, "WORKLOAD_UNAVAILABLE")
    assert error.status == error.status_code == status
    assert error.content == response.content
    assert error.body == PLATFORM
    assert_response_snapshot(error.response, response)
    assert error.request_id == "safe-id"
    assert str(error).endswith(" WORKLOAD_UNAVAILABLE: The workload is not available.")
    assert "Do not recreate" not in str(error)
    assert error.message == str(error)


def test_creation_timeout_keeps_fields_and_gains_response_metadata():
    body = {"code": "CREATION_TIMEOUT", "message": "too slow"}
    response = httpx.Response(408, json=body, headers={"X-Cf-Request-Id": "timeout-id"})
    error = SandboxCreationTimeoutError("sbx", 10, body, response=response)
    assert is_blaxel_error(error, "CREATION_TIMEOUT")
    assert error.status == error.status_code == 408
    assert error.data is body
    assert error.body is body
    assert error.sandbox_name == "sbx"
    assert error.timeout == 10
    assert error.request_id == "timeout-id"
    assert (
        str(error) == "Sandbox sbx was not ready within 10s; the creation was cancelled. too slow"
    )


@pytest.mark.parametrize("sync", [True, False])
@pytest.mark.asyncio
async def test_high_level_creation_metadata_sync_and_async(sync):
    response = httpx.Response(409, json=ACTION, headers={"X-Cf-Request-Id": "creation-id"})
    transport = httpx.MockTransport(lambda _: response)
    client = Client(base_url="https://api.test", httpx_args={"transport": transport})
    target = "blaxel.core.sandbox.sync.sandbox" if sync else "blaxel.core.sandbox.default.sandbox"
    with patch(f"{target}.client", client):
        with pytest.raises(SandboxAPIError) as caught:
            if sync:
                SyncSandboxInstance.create(CONFIG)
            else:
                await SandboxInstance.create(CONFIG)
    error = caught.value
    assert is_blaxel_error(error, "SANDBOX_ALREADY_EXISTS")
    assert error.status == 409
    assert error.body == ACTION
    assert error.request_id == "creation-id"
    assert_response_snapshot(error.response, response)
    # Create names the status and code in the message; the body keeps the API's own.
    assert error.message == f"{ACTION['message']} (HTTP 409 SANDBOX_ALREADY_EXISTS)"
    if sync:
        client.get_httpx_client().close()
    else:
        await client.get_async_httpx_client().aclose()


@pytest.mark.parametrize("sync", [True, False])
@pytest.mark.asyncio
async def test_modeled_error_return_values_are_unchanged(sync):
    transport = httpx.MockTransport(lambda _: httpx.Response(404, json=GENERIC))
    client = Client(base_url="https://api.test", httpx_args={"transport": transport})
    result = (
        get_sandbox.sync("missing", client=client)
        if sync
        else await get_sandbox.asyncio("missing", client=client)
    )
    assert isinstance(result, Error)
    assert not is_blaxel_error(result)
    assert result.code == 404
    assert result.to_dict() == GENERIC
    if sync:
        client.get_httpx_client().close()
    else:
        await client.get_async_httpx_client().aclose()


def test_modeled_creation_and_sandbox_error_values_are_unchanged():
    result = create_sandbox._parse_response(
        client=Client(base_url="https://api.test"), response=httpx.Response(409, json=ACTION)
    )
    assert isinstance(result, SandboxError)
    assert result.to_dict() == ACTION
    result2 = get_process_identifier._parse_response(
        client=SandboxClient(base_url="https://sandbox.test"),
        response=httpx.Response(404, json={"error": "missing"}),
    )
    assert isinstance(result2, ErrorResponse)
    assert result2.to_dict() == {"error": "missing"}


def test_generated_schema_mismatch_raises_the_typed_status_error():
    with pytest.raises(errors.UnexpectedStatus) as excinfo:
        create_sandbox._parse_response(
            client=Client(base_url="https://api.test"),
            response=httpx.Response(401, json=PLATFORM),
        )

    assert excinfo.value.status_code == 401
    assert excinfo.value.body == PLATFORM
    assert excinfo.value.code == "WORKLOAD_UNAVAILABLE"
    assert excinfo.value.retryable is True


@pytest.mark.parametrize("sync", [True, False])
@pytest.mark.asyncio
async def test_network_errors_are_not_wrapped(sync):
    def fail(request):
        raise httpx.ConnectError("offline", request=request)

    client = Client(
        base_url="https://api.test", httpx_args={"transport": httpx.MockTransport(fail)}
    )
    with pytest.raises(httpx.ConnectError):
        if sync:
            get_sandbox.sync("missing", client=client)
        else:
            await get_sandbox.asyncio("missing", client=client)
    if sync:
        client.get_httpx_client().close()
    else:
        await client.get_async_httpx_client().aclose()


@pytest.mark.parametrize("module", [errors, sandbox_errors])
def test_status_header_metadata_keeps_legacy_retry_fields(module):
    error = module.from_response(
        429,
        b"unavailable",
        {"X-Blaxel-Error-Code": "TOKEN_REVOKED", "Retry-After": "7", "CF-Ray": "ray"},
    )
    assert is_blaxel_error(error, "TOKEN_REVOKED")
    assert error.error_code is None  # existing body-only, stable-code attribute
    assert error.retryable is True
    assert error.retry_after_seconds == 7
    assert error.request_id == "ray"
    assert error.body == "unavailable"
    assert str(error) == "HTTP 429 Too Many Requests"


@pytest.mark.parametrize("module", [errors, sandbox_errors])
def test_legacy_retry_metadata_inspection_stays_bounded(module):
    content = b'{"retryable":true,"padding":"' + b"x" * (64 * 1024) + b'"}'
    error = module.from_response(429, content)
    assert error.retryable is None
    assert error.body["retryable"] is True


@pytest.mark.parametrize("content", [b"[1, 2]", b"null"])
def test_response_error_unsupported_json_body_behavior_is_unchanged(content):
    with pytest.raises(TypeError):
        ResponseError(httpx.Response(502, content=content))


@pytest.mark.parametrize("sync", [True, False])
@pytest.mark.asyncio
async def test_creation_timeout_keeps_response_headers_sync_and_async(sync):
    body = {"code": "CREATION_TIMEOUT", "message": "too slow"}
    response = httpx.Response(408, json=body, headers={"X-Cf-Request-Id": "deadline-id"})
    client = Client(
        base_url="https://api.test",
        httpx_args={"transport": httpx.MockTransport(lambda _: response)},
    )
    target = "blaxel.core.sandbox.sync.sandbox" if sync else "blaxel.core.sandbox.default.sandbox"
    with patch(f"{target}.client", client):
        with pytest.raises(SandboxCreationTimeoutError) as caught:
            if sync:
                SyncSandboxInstance.create(CONFIG)
            else:
                await SandboxInstance.create(CONFIG)
    error = caught.value
    assert error.request_id == "deadline-id"
    assert error.body == error.data == body
    assert_response_snapshot(error.response, response)
    assert error.__cause__ is not None
    if sync:
        client.get_httpx_client().close()
    else:
        await client.get_async_httpx_client().aclose()


@pytest.mark.parametrize(
    "factory",
    [
        lambda r: BlaxelError("failed", response=r),
        lambda r: SandboxCreationTimeoutError("sbx", 10, GENERIC, response=r),
        lambda r: errors.from_response(404, r.content, r.headers, response=r),
        lambda r: sandbox_errors.from_response(404, r.content, r.headers, response=r),
    ],
)
def test_error_response_does_not_retain_authenticated_requests(factory):
    response = authenticated_response()
    error = factory(response)
    assert_response_snapshot(error.response, response)
    assert error.request_id == "safe-request-id"
    # Do not mutate the source response, or the normal client/request path.
    assert response.request.headers["x-blaxel-authorization"] == "private-blaxel-token"
    assert len(response.history) == 1


@pytest.mark.parametrize(
    "cls", [SandboxAPIError, DriveAPIError, VolumeAPIError, SnapshotAPIError, ApplicationAPIError]
)
def test_wrapper_and_returned_error_model_do_not_retain_authenticated_requests(cls):
    response = authenticated_response()
    parsed = get_sandbox._parse_response(
        client=Client(base_url="https://api.test"), response=response
    )
    assert isinstance(parsed, Error)
    assert_response_snapshot(parsed._response, response)
    error = cls("failed", 404, parsed.error, error=parsed)
    assert_response_snapshot(error.response, response)
    assert error.body == GENERIC


@pytest.mark.parametrize("sandbox_api", [False, True])
def test_other_generated_error_models_do_not_retain_authenticated_requests(sandbox_api):
    original = authenticated_response()
    response = httpx.Response(
        404 if sandbox_api else 409,
        json={"error": "missing"} if sandbox_api else ACTION,
        request=original.request,
        headers=original.headers,
        extensions=original.extensions,
    )
    if sandbox_api:
        parsed = get_process_identifier._parse_response(
            client=SandboxClient(base_url="https://sandbox.test"), response=response
        )
        assert isinstance(parsed, ErrorResponse)
    else:
        parsed = create_sandbox._parse_response(
            client=Client(base_url="https://api.test"), response=response
        )
        assert isinstance(parsed, SandboxError)
    assert_response_snapshot(parsed._response, response)


def test_response_error_preserves_original_response_request_url_and_data_identity():
    response = authenticated_response()
    data = response.json()
    with patch.object(response, "json", return_value=data):
        error = ResponseError(response)
    assert error.response is response
    assert error.response.request is response.request
    assert error.response.url == response.request.url
    assert error.response.history is response.history
    assert error.data is data
    assert data == {**GENERIC, "status": 404, "statusText": "Not Found"}
    assert error.body == GENERIC
    assert error.body is not data


def test_snapshot_preserves_decoded_compressed_content_and_response_metadata():
    response = httpx.Response(
        404,
        content=gzip.compress('{"error":"café"}'.encode()),
        headers={
            "Content-Encoding": "gzip",
            "Content-Type": "application/json; charset=utf-8",
            "X-Cf-Request-Id": "gzip-id",
        },
        request=httpx.Request("GET", "https://api.test"),
        extensions={"reason_phrase": b"Custom Not Found", "http_version": b"HTTP/2"},
    )
    error = BlaxelError("failed", response=response)
    assert_response_snapshot(error.response, response)
    assert error.body == {"error": "café"}
    assert error.response is not None
    assert error.response.json() == error.body
    assert error.request_id == "gzip-id"


def test_known_code_literal_matches_typescript_contract():
    # Exact union from the TypeScript error-types catalog, including forward-compatibility gaps
    # deliberately excluded (generic sandbox/process error messages are not codes).
    expected = """
    ROUTE_NOT_FOUND WORKLOAD_NOT_FOUND WORKSPACE_NOT_FOUND WORKLOAD_UNAVAILABLE
    WORKLOAD_FAILED WORKLOAD_DELETED ROUTING_UNAVAILABLE AUTHENTICATION_REQUIRED
    AUTHENTICATION_FAILED
    TOKEN_REVOKED FORBIDDEN BAD_REQUEST USAGE_LIMIT_EXCEEDED POLICY_VIOLATION
    UPSTREAM_CONNECT_FAILED UPSTREAM_CONNECT_TIMEOUT UPSTREAM_ERROR UPSTREAM_TIMEOUT
    GATEWAY_INTERNAL_ERROR UNAUTHORIZED UNAUTHORIZED_WORKSPACE AUTHENTICATION_UNAVAILABLE
    WORKSPACE_REQUIRED READ_FAILED PARSE_FAILED VALIDATION_FAILED VALIDATION_ERROR
    INVALID_INPUT INVALID_IMAGE IMAGE_NOT_FOUND UPLOAD_NOT_SUPPORTED UNSUPPORTED_GENERATION
    KERNEL_GENERATION_MISMATCH INVALID_PORTS INVALID_REGION REGION_MISMATCH INVALID_VOLUME
    INVALID_VOLUME_COUNT INVALID_VOLUME_REGION VOLUME_ALREADY_ATTACHED VOLUME_PROVIDER_MISMATCH
    VOLUME_NOT_FOUND ACCOUNT_NOT_FOUND SANDBOX_ALREADY_EXISTS SANDBOX_DELETION_IN_PROGRESS
    SANDBOX_DELETED VOLUME_DELETED CREATION_TIMEOUT QUOTA_EXCEEDED RATE_LIMIT_EXCEEDED
    WORKSPACE_RATE_LIMIT_EXCEEDED SERVICE_UNAVAILABLE DATABASE_ERROR LOCK_ACQUISITION_FAILED
    VOLUME_LOOKUP_FAILED BUILD_TRIGGER_ERROR PRESIGNED_URL_ERROR UPLOAD_UNAVAILABLE
    DEPLOYMENT_FAILED CLUSTER_GATEWAY_ERROR LOCKDOWN_ERROR PROXY_CONFIG_ERROR
    VALIDATED_DATA_ERROR WORKSPACE_DATA_MISSING CALLBACK_SEND_FAILED FORK_FAILED
    HANDLER_ERROR INTERNAL_ERROR UNKNOWN_ERROR REQUEST_BLOCKED
    WORKSPACE_ACCESS_DENIED REQUEST_EXCEEDS_LIMIT PLAN_LIMIT_REACHED ACCOUNT_SUSPENDED
    FORK_LIMIT_REACHED ONLY_ONE_ALLOWED JOB_CAPACITY_EXCEEDED BUILD_QUEUE_FULL
    RESOURCE_NOT_FOUND DRIVE_ACCESS_TOKEN_REQUIRED REGION_RATE_LIMIT_EXCEEDED FEATURE_NOT_ENABLED
    """.split()
    assert set(get_args(BlaxelErrorCode)) == set(expected)


def test_missing_image_is_not_a_gateway_404():
    body: BlaxelApiErrorBody = {
        "code": 404,
        "error": "Image not found",
        "error_code": "RESOURCE_NOT_FOUND",
        "retryable": False,
    }
    transport = httpx.MockTransport(lambda _: httpx.Response(404, json=body))
    with Client(base_url="https://api.test/v0", httpx_args={"transport": transport}) as client:
        with pytest.raises(BlaxelError) as caught:
            get_image.sync_detailed("sandbox", "missing", client=client)
    assert caught.value.status == 404
    assert is_blaxel_error(caught.value, "RESOURCE_NOT_FOUND")
    assert caught.value.origin is None
    assert not is_blaxel_error(
        BlaxelError("gateway", status=404, body=PLATFORM), "RESOURCE_NOT_FOUND"
    )


def test_registered_error_code_wins_over_the_numeric_status_code():
    body = {"error": "quota", "code": 429, "error_code": "QUOTA_EXCEEDED", "request_id": "trace-1"}
    error = BlaxelError("quota", status=429, body=body, headers={"CF-Ray": "ray"})
    assert error.code == "QUOTA_EXCEEDED"
    assert is_blaxel_error(error, "QUOTA_EXCEEDED")
    assert error.request_id == "trace-1"


def test_v1_details_error_code_wins_over_the_generic_v1_code():
    body = {
        "code": "FORBIDDEN",
        "message": "This API key does not have permission to perform this operation.",
        "details": {
            "error_code": "WORKSPACE_ACCESS_DENIED",
            "retryable": False,
            "safe_to_retry_request": False,
            "dispatch_state": "not_dispatched",
        },
    }
    error = BlaxelError("forbidden", status=403, body=body)
    assert error.code == "WORKSPACE_ACCESS_DENIED"
    assert error.retryable is False
    assert error.safe_to_retry_request is False
    assert error.dispatch_state == "not_dispatched"


def test_x_should_retry_wins_over_the_body():
    body = {"code": "SOMETHING", "retryable": True}
    error = BlaxelError("x", status=429, body=body, headers={"X-Should-Retry": "false"})
    assert error.retryable is False
    error = BlaxelError(
        "x", status=503, body={"retryable": False}, headers={"x-should-retry": "true"}
    )
    assert error.retryable is True


@pytest.mark.parametrize("module", [errors, sandbox_errors])
def test_typed_status_reads_error_code_before_the_numeric_code(module):
    error = module.from_response(
        429, b'{"error":"Image storage quota reached","code":429,"error_code":"QUOTA_EXCEEDED"}'
    )
    assert isinstance(error, module.QuotaExceededError)
    assert error.error_code == "QUOTA_EXCEEDED"
    assert error.retryable is False


FEATURE_MESSAGE = "Sandbox snapshot/fork feature is not enabled for this workspace"
FEATURE_V0 = {
    "error": FEATURE_MESSAGE,
    "code": 403,
    "error_code": "FEATURE_NOT_ENABLED",
    "feature": "fork",
    "message": FEATURE_MESSAGE,
    "retryable": False,
    "status": 403,
    "origin": "platform",
}
FEATURE_FORK = {
    "code": "FEATURE_NOT_ENABLED",
    "feature": "fork",
    "message": FEATURE_MESSAGE,
    "status_code": 403,
}


@pytest.mark.parametrize("module", [errors, sandbox_errors])
@pytest.mark.parametrize("body", [FEATURE_V0, FEATURE_FORK])
def test_feature_not_enabled_from_a_generated_status_error(module, body):
    response = httpx.Response(403, json=body)
    error = module.from_response(403, response.content, response.headers, response=response)
    assert is_feature_not_enabled_error(error)
    assert is_feature_not_enabled_error(error, "fork")
    assert not is_feature_not_enabled_error(error, "drives")
    assert error.feature == "fork"
    assert error.status == 403


def test_feature_not_enabled_on_a_resource_wrapper_keeps_its_legacy_code():
    response = httpx.Response(403, json=FEATURE_V0)
    error = SnapshotAPIError(FEATURE_MESSAGE, 403, FEATURE_MESSAGE, response=response)
    assert error.code == FEATURE_MESSAGE
    assert is_feature_not_enabled_error(error, "fork")
    assert error.feature == "fork"


def test_feature_not_enabled_from_the_header_alone():
    error = BlaxelError(
        "denied",
        response=httpx.Response(
            403, json={"error": "denied"}, headers={"X-Blaxel-Error-Code": "FEATURE_NOT_ENABLED"}
        ),
    )
    assert is_feature_not_enabled_error(error)
    assert not is_feature_not_enabled_error(error, "fork")
    assert error.feature is None


@pytest.mark.parametrize(
    "body",
    [
        {"error": "no role in workspace", "code": 403, "error_code": "WORKSPACE_ACCESS_DENIED"},
        {"code": "UNAUTHORIZED", "message": "denied", "status_code": 403},
        {"code": 403, "error": FEATURE_MESSAGE},
        {"code": "FORK_FAILED", "message": "boom", "status_code": 500, "feature": "fork"},
    ],
)
def test_other_errors_are_not_feature_not_enabled(body):
    error = BlaxelError("x", response=httpx.Response(403, json=body))
    assert not is_feature_not_enabled_error(error)
    assert not is_feature_not_enabled_error(error, "fork")


def test_feature_not_enabled_needs_a_blaxel_error():
    for other in (None, FEATURE_MESSAGE, ValueError(FEATURE_MESSAGE), FEATURE_FORK):
        assert not is_feature_not_enabled_error(other)
