from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    path: str,
    *,
    ignore: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["ignore"] = ignore

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/watch/filesystem/{path}".format(
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> ErrorResponse | str | None:
    if response.status_code == 200:
        response_200 = response.text
        return response_200

    if response.status_code == 400:
        response_400 = ErrorResponse.from_dict(response.text)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 500:
        response_500 = ErrorResponse.from_dict(response.text)

        errors.retain_response(response_500, response)
        return response_500

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[ErrorResponse | str]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    path: str,
    *,
    client: Client,
    ignore: str | Unset = UNSET,
) -> Response[ErrorResponse | str]:
    """Stream file modification events in a directory

     Streams change events for a directory until the client disconnects.

    The body is JSON lines (sent with `Content-Type: text/plain`): one event object per line, e.g.
    `{"op":"WRITE","name":"main.go","path":"/app/src","error":null}`. `op` is the fsnotify operation
    (CREATE, WRITE, REMOVE, RENAME or CHMOD, several can be joined with `|`), `name` the base name of
    the changed entry, `path` the directory containing it, and `error` is always null. A `[keepalive]`
    line (not JSON) is sent every 30 seconds. The response starts once the watch is registered, and the
    stream ends when the watched directory is removed or renamed, or when events were dropped because
    the kernel queue overflowed (reopen and resync).
    Only the directory's direct entries are watched. To also watch every subdirectory, including ones
    created later, end the path with `/**`. The stream reports subsequent changes without an initial
    snapshot. When a new directory is detected, synthetic CREATE events are emitted for entries already
    present inside it to cover changes before its watch was registered.

    Args:
        path (str):
        ignore (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | str]
    """

    kwargs = _get_kwargs(
        path=path,
        ignore=ignore,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    path: str,
    *,
    client: Client,
    ignore: str | Unset = UNSET,
) -> ErrorResponse | str | None:
    """Stream file modification events in a directory

     Streams change events for a directory until the client disconnects.

    The body is JSON lines (sent with `Content-Type: text/plain`): one event object per line, e.g.
    `{"op":"WRITE","name":"main.go","path":"/app/src","error":null}`. `op` is the fsnotify operation
    (CREATE, WRITE, REMOVE, RENAME or CHMOD, several can be joined with `|`), `name` the base name of
    the changed entry, `path` the directory containing it, and `error` is always null. A `[keepalive]`
    line (not JSON) is sent every 30 seconds. The response starts once the watch is registered, and the
    stream ends when the watched directory is removed or renamed, or when events were dropped because
    the kernel queue overflowed (reopen and resync).
    Only the directory's direct entries are watched. To also watch every subdirectory, including ones
    created later, end the path with `/**`. The stream reports subsequent changes without an initial
    snapshot. When a new directory is detected, synthetic CREATE events are emitted for entries already
    present inside it to cover changes before its watch was registered.

    Args:
        path (str):
        ignore (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | str
    """

    return sync_detailed(
        path=path,
        client=client,
        ignore=ignore,
    ).parsed


async def asyncio_detailed(
    path: str,
    *,
    client: Client,
    ignore: str | Unset = UNSET,
) -> Response[ErrorResponse | str]:
    """Stream file modification events in a directory

     Streams change events for a directory until the client disconnects.

    The body is JSON lines (sent with `Content-Type: text/plain`): one event object per line, e.g.
    `{"op":"WRITE","name":"main.go","path":"/app/src","error":null}`. `op` is the fsnotify operation
    (CREATE, WRITE, REMOVE, RENAME or CHMOD, several can be joined with `|`), `name` the base name of
    the changed entry, `path` the directory containing it, and `error` is always null. A `[keepalive]`
    line (not JSON) is sent every 30 seconds. The response starts once the watch is registered, and the
    stream ends when the watched directory is removed or renamed, or when events were dropped because
    the kernel queue overflowed (reopen and resync).
    Only the directory's direct entries are watched. To also watch every subdirectory, including ones
    created later, end the path with `/**`. The stream reports subsequent changes without an initial
    snapshot. When a new directory is detected, synthetic CREATE events are emitted for entries already
    present inside it to cover changes before its watch was registered.

    Args:
        path (str):
        ignore (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | str]
    """

    kwargs = _get_kwargs(
        path=path,
        ignore=ignore,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    path: str,
    *,
    client: Client,
    ignore: str | Unset = UNSET,
) -> ErrorResponse | str | None:
    """Stream file modification events in a directory

     Streams change events for a directory until the client disconnects.

    The body is JSON lines (sent with `Content-Type: text/plain`): one event object per line, e.g.
    `{"op":"WRITE","name":"main.go","path":"/app/src","error":null}`. `op` is the fsnotify operation
    (CREATE, WRITE, REMOVE, RENAME or CHMOD, several can be joined with `|`), `name` the base name of
    the changed entry, `path` the directory containing it, and `error` is always null. A `[keepalive]`
    line (not JSON) is sent every 30 seconds. The response starts once the watch is registered, and the
    stream ends when the watched directory is removed or renamed, or when events were dropped because
    the kernel queue overflowed (reopen and resync).
    Only the directory's direct entries are watched. To also watch every subdirectory, including ones
    created later, end the path with `/**`. The stream reports subsequent changes without an initial
    snapshot. When a new directory is detected, synthetic CREATE events are emitted for entries already
    present inside it to cover changes before its watch was registered.

    Args:
        path (str):
        ignore (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | str
    """

    return (
        await asyncio_detailed(
            path=path,
            client=client,
            ignore=ignore,
        )
    ).parsed
