from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.file_request import FileRequest
from ...models.put_filesystem_path_files_body import PutFilesystemPathFilesBody
from ...models.success_response import SuccessResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    path: str,
    *,
    body: FileRequest | PutFilesystemPathFilesBody | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/filesystem/{path}".format(
            path=quote(str(path), safe=""),
        ),
    }

    if isinstance(body, FileRequest | dict):
        if type(body) is dict:
            _kwargs["json"] = body
        else:
            _kwargs["json"] = body.to_dict()

        headers["Content-Type"] = "application/json"
    if isinstance(body, PutFilesystemPathFilesBody):
        _kwargs["files"] = body.to_multipart()

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> ErrorResponse | SuccessResponse | None:
    if response.status_code == 200:
        response_200 = SuccessResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 422:
        response_422 = errors.parse_error(response, ErrorResponse.from_dict)

        errors.retain_response(response_422, response)
        return response_422

    if response.status_code == 500:
        response_500 = errors.parse_error(response, ErrorResponse.from_dict)

        errors.retain_response(response_500, response)
        return response_500

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[ErrorResponse | SuccessResponse]:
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
    body: FileRequest | PutFilesystemPathFilesBody | Unset = UNSET,
) -> Response[ErrorResponse | SuccessResponse]:
    """Create or update a file or directory

     Create or update a file or directory.

    Idempotent: an existing file is overwritten (truncated, not appended to) and an existing directory
    is kept, so retrying the same request is safe.

    Send either a JSON body (FileRequest) or `multipart/form-data` for binary files. Multipart fields,
    in any order: `file` (required, the file content), `permissions` (optional octal mode such as
    `0755`, applied when the file is created, default `0644`; an existing file keeps its mode), `path`
    (optional, ignored: the target is always the URL path).

    Args:
        path (str):
        body (FileRequest):
        body (PutFilesystemPathFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | SuccessResponse]
    """

    kwargs = _get_kwargs(
        path=path,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    path: str,
    *,
    client: Client,
    body: FileRequest | PutFilesystemPathFilesBody | Unset = UNSET,
) -> ErrorResponse | SuccessResponse | None:
    """Create or update a file or directory

     Create or update a file or directory.

    Idempotent: an existing file is overwritten (truncated, not appended to) and an existing directory
    is kept, so retrying the same request is safe.

    Send either a JSON body (FileRequest) or `multipart/form-data` for binary files. Multipart fields,
    in any order: `file` (required, the file content), `permissions` (optional octal mode such as
    `0755`, applied when the file is created, default `0644`; an existing file keeps its mode), `path`
    (optional, ignored: the target is always the URL path).

    Args:
        path (str):
        body (FileRequest):
        body (PutFilesystemPathFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | SuccessResponse
    """

    return sync_detailed(
        path=path,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    path: str,
    *,
    client: Client,
    body: FileRequest | PutFilesystemPathFilesBody | Unset = UNSET,
) -> Response[ErrorResponse | SuccessResponse]:
    """Create or update a file or directory

     Create or update a file or directory.

    Idempotent: an existing file is overwritten (truncated, not appended to) and an existing directory
    is kept, so retrying the same request is safe.

    Send either a JSON body (FileRequest) or `multipart/form-data` for binary files. Multipart fields,
    in any order: `file` (required, the file content), `permissions` (optional octal mode such as
    `0755`, applied when the file is created, default `0644`; an existing file keeps its mode), `path`
    (optional, ignored: the target is always the URL path).

    Args:
        path (str):
        body (FileRequest):
        body (PutFilesystemPathFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | SuccessResponse]
    """

    kwargs = _get_kwargs(
        path=path,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    path: str,
    *,
    client: Client,
    body: FileRequest | PutFilesystemPathFilesBody | Unset = UNSET,
) -> ErrorResponse | SuccessResponse | None:
    """Create or update a file or directory

     Create or update a file or directory.

    Idempotent: an existing file is overwritten (truncated, not appended to) and an existing directory
    is kept, so retrying the same request is safe.

    Send either a JSON body (FileRequest) or `multipart/form-data` for binary files. Multipart fields,
    in any order: `file` (required, the file content), `permissions` (optional octal mode such as
    `0755`, applied when the file is created, default `0644`; an existing file keeps its mode), `path`
    (optional, ignored: the target is always the URL path).

    Args:
        path (str):
        body (FileRequest):
        body (PutFilesystemPathFilesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | SuccessResponse
    """

    return (
        await asyncio_detailed(
            path=path,
            client=client,
            body=body,
        )
    ).parsed
