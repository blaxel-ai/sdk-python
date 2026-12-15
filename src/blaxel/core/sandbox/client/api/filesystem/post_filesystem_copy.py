from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.copy_request import CopyRequest
from ...models.copy_response import CopyResponse
from ...models.error_response import ErrorResponse
from ...types import Response


def _get_kwargs(
    *,
    body: CopyRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/filesystem-copy",
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> CopyResponse | ErrorResponse | None:
    if response.status_code == 200:
        response_200 = CopyResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 409:
        response_409 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_409, response)
        return response_409

    if response.status_code == 422:
        response_422 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_422, response)
        return response_422

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[CopyResponse | ErrorResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    body: CopyRequest,
) -> Response[CopyResponse | ErrorResponse]:
    """Copy a file or directory

     Recursively copy a file or directory in one request, placed like `cp -r`: when destination is an
    existing directory (or a symlink to one), the copy goes inside it, named after source; otherwise
    destination is the copy's path. Relative paths use the filesystem working directory. Source symlinks
    are copied as symlinks; special files are refused. By default existing files are overwritten and
    existing directories merged.

    With noOverwrite=true, every entry is created exclusively (O_EXCL, mkdir, symlink), with no check-
    then-write race: an existing final target, including an empty directory or a dangling symlink,
    returns 409 with code FILE_ALREADY_EXISTS and is left unchanged. A copy is not a transaction: on a
    later failure, entries it already created remain.

    Args:
        body (CopyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CopyResponse | ErrorResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    body: CopyRequest,
) -> CopyResponse | ErrorResponse | None:
    """Copy a file or directory

     Recursively copy a file or directory in one request, placed like `cp -r`: when destination is an
    existing directory (or a symlink to one), the copy goes inside it, named after source; otherwise
    destination is the copy's path. Relative paths use the filesystem working directory. Source symlinks
    are copied as symlinks; special files are refused. By default existing files are overwritten and
    existing directories merged.

    With noOverwrite=true, every entry is created exclusively (O_EXCL, mkdir, symlink), with no check-
    then-write race: an existing final target, including an empty directory or a dangling symlink,
    returns 409 with code FILE_ALREADY_EXISTS and is left unchanged. A copy is not a transaction: on a
    later failure, entries it already created remain.

    Args:
        body (CopyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CopyResponse | ErrorResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    body: CopyRequest,
) -> Response[CopyResponse | ErrorResponse]:
    """Copy a file or directory

     Recursively copy a file or directory in one request, placed like `cp -r`: when destination is an
    existing directory (or a symlink to one), the copy goes inside it, named after source; otherwise
    destination is the copy's path. Relative paths use the filesystem working directory. Source symlinks
    are copied as symlinks; special files are refused. By default existing files are overwritten and
    existing directories merged.

    With noOverwrite=true, every entry is created exclusively (O_EXCL, mkdir, symlink), with no check-
    then-write race: an existing final target, including an empty directory or a dangling symlink,
    returns 409 with code FILE_ALREADY_EXISTS and is left unchanged. A copy is not a transaction: on a
    later failure, entries it already created remain.

    Args:
        body (CopyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CopyResponse | ErrorResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    body: CopyRequest,
) -> CopyResponse | ErrorResponse | None:
    """Copy a file or directory

     Recursively copy a file or directory in one request, placed like `cp -r`: when destination is an
    existing directory (or a symlink to one), the copy goes inside it, named after source; otherwise
    destination is the copy's path. Relative paths use the filesystem working directory. Source symlinks
    are copied as symlinks; special files are refused. By default existing files are overwritten and
    existing directories merged.

    With noOverwrite=true, every entry is created exclusively (O_EXCL, mkdir, symlink), with no check-
    then-write race: an existing final target, including an empty directory or a dangling symlink,
    returns 409 with code FILE_ALREADY_EXISTS and is left unchanged. A copy is not a transaction: on a
    later failure, entries it already created remain.

    Args:
        body (CopyRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CopyResponse | ErrorResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
