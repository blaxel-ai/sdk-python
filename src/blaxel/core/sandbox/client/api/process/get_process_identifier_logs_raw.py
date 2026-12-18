from http import HTTPStatus
from io import BytesIO
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.get_process_identifier_logs_raw_stream import GetProcessIdentifierLogsRawStream
from ...types import UNSET, File, Response, Unset


def _get_kwargs(
    identifier: str,
    *,
    stream: GetProcessIdentifierLogsRawStream | Unset = UNSET,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_stream: str | Unset = UNSET
    if not isinstance(stream, Unset):
        json_stream = stream.value

    params["stream"] = json_stream

    params["offset"] = offset

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/process/{identifier}/logs/raw".format(
            identifier=quote(str(identifier), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> ErrorResponse | File | None:
    if response.status_code == 200:
        response_200 = File(payload=BytesIO(response.content))

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 404:
        response_404 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_404, response)
        return response_404

    if response.status_code == 416:
        response_416 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_416, response)
        return response_416

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[ErrorResponse | File]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    identifier: str,
    *,
    client: Client,
    stream: GetProcessIdentifierLogsRawStream | Unset = UNSET,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[ErrorResponse | File]:
    """Read a range of process output

     Returns the raw bytes of one output stream of a process, read from its log file, with no size cap
    other than what the sandbox retains. GET /process/{identifier} and /wait inline only the last 64 KB
    of each stream and GET /process/{identifier}/logs the last 4 MB; this endpoint returns everything
    retained, or the range asked for.
    Offsets are absolute: offset N is the Nth byte the stream ever produced. Read a long output in
    pieces, or follow a running process, by asking for the next range at X-Log-Offset plus the length of
    the body. Once X-Process-Status is no longer `running` and the offset reaches X-Log-Size, the output
    is complete.
    The sandbox keeps the last 32 MB of each stream at most, and less when many processes share the
    guest's memory: output before X-Log-Retained-Offset is gone. A request for an offset before it
    starts at X-Log-Retained-Offset instead and sets X-Log-Truncated.

    Args:
        identifier (str):
        stream (GetProcessIdentifierLogsRawStream | Unset):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | File]
    """

    kwargs = _get_kwargs(
        identifier=identifier,
        stream=stream,
        offset=offset,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    identifier: str,
    *,
    client: Client,
    stream: GetProcessIdentifierLogsRawStream | Unset = UNSET,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> ErrorResponse | File | None:
    """Read a range of process output

     Returns the raw bytes of one output stream of a process, read from its log file, with no size cap
    other than what the sandbox retains. GET /process/{identifier} and /wait inline only the last 64 KB
    of each stream and GET /process/{identifier}/logs the last 4 MB; this endpoint returns everything
    retained, or the range asked for.
    Offsets are absolute: offset N is the Nth byte the stream ever produced. Read a long output in
    pieces, or follow a running process, by asking for the next range at X-Log-Offset plus the length of
    the body. Once X-Process-Status is no longer `running` and the offset reaches X-Log-Size, the output
    is complete.
    The sandbox keeps the last 32 MB of each stream at most, and less when many processes share the
    guest's memory: output before X-Log-Retained-Offset is gone. A request for an offset before it
    starts at X-Log-Retained-Offset instead and sets X-Log-Truncated.

    Args:
        identifier (str):
        stream (GetProcessIdentifierLogsRawStream | Unset):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | File
    """

    return sync_detailed(
        identifier=identifier,
        client=client,
        stream=stream,
        offset=offset,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    identifier: str,
    *,
    client: Client,
    stream: GetProcessIdentifierLogsRawStream | Unset = UNSET,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[ErrorResponse | File]:
    """Read a range of process output

     Returns the raw bytes of one output stream of a process, read from its log file, with no size cap
    other than what the sandbox retains. GET /process/{identifier} and /wait inline only the last 64 KB
    of each stream and GET /process/{identifier}/logs the last 4 MB; this endpoint returns everything
    retained, or the range asked for.
    Offsets are absolute: offset N is the Nth byte the stream ever produced. Read a long output in
    pieces, or follow a running process, by asking for the next range at X-Log-Offset plus the length of
    the body. Once X-Process-Status is no longer `running` and the offset reaches X-Log-Size, the output
    is complete.
    The sandbox keeps the last 32 MB of each stream at most, and less when many processes share the
    guest's memory: output before X-Log-Retained-Offset is gone. A request for an offset before it
    starts at X-Log-Retained-Offset instead and sets X-Log-Truncated.

    Args:
        identifier (str):
        stream (GetProcessIdentifierLogsRawStream | Unset):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | File]
    """

    kwargs = _get_kwargs(
        identifier=identifier,
        stream=stream,
        offset=offset,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    identifier: str,
    *,
    client: Client,
    stream: GetProcessIdentifierLogsRawStream | Unset = UNSET,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> ErrorResponse | File | None:
    """Read a range of process output

     Returns the raw bytes of one output stream of a process, read from its log file, with no size cap
    other than what the sandbox retains. GET /process/{identifier} and /wait inline only the last 64 KB
    of each stream and GET /process/{identifier}/logs the last 4 MB; this endpoint returns everything
    retained, or the range asked for.
    Offsets are absolute: offset N is the Nth byte the stream ever produced. Read a long output in
    pieces, or follow a running process, by asking for the next range at X-Log-Offset plus the length of
    the body. Once X-Process-Status is no longer `running` and the offset reaches X-Log-Size, the output
    is complete.
    The sandbox keeps the last 32 MB of each stream at most, and less when many processes share the
    guest's memory: output before X-Log-Retained-Offset is gone. A request for an offset before it
    starts at X-Log-Retained-Offset instead and sets X-Log-Truncated.

    Args:
        identifier (str):
        stream (GetProcessIdentifierLogsRawStream | Unset):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | File
    """

    return (
        await asyncio_detailed(
            identifier=identifier,
            client=client,
            stream=stream,
            offset=offset,
            limit=limit,
        )
    ).parsed
