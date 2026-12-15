from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.directory import Directory
from ...models.error_response import ErrorResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    path: str,
    *,
    recursive: bool | Unset = UNSET,
    content: bool | Unset = UNSET,
    patterns: str | Unset = UNSET,
    exclude_dirs: str | Unset = UNSET,
    exclude_hidden: bool | Unset = UNSET,
    max_files: int | Unset = UNSET,
    max_bytes: int | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["recursive"] = recursive

    params["content"] = content

    params["patterns"] = patterns

    params["excludeDirs"] = exclude_dirs

    params["excludeHidden"] = exclude_hidden

    params["maxFiles"] = max_files

    params["maxBytes"] = max_bytes

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/filesystem/tree/{path}".format(
            path=quote(str(path), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Directory | ErrorResponse | None:
    if response.status_code == 200:
        response_200 = Directory.from_dict(response.json())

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
) -> Response[Directory | ErrorResponse]:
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
    recursive: bool | Unset = UNSET,
    content: bool | Unset = UNSET,
    patterns: str | Unset = UNSET,
    exclude_dirs: str | Unset = UNSET,
    exclude_hidden: bool | Unset = UNSET,
    max_files: int | Unset = UNSET,
    max_bytes: int | Unset = UNSET,
) -> Response[Directory | ErrorResponse]:
    """Get directory tree

     List a directory. Without query parameters, `files` and `subdirectories` hold its direct children.

    With `recursive=true`, they hold every file and directory below the path (flat, with full paths).
    With `content=true`, each regular file (or symlink to one) also carries its `content` as UTF-8 text,
    like a JSON file read; other entries have no `content`. `patterns`, `excludeDirs` and
    `excludeHidden` select entries the same way as find, but nothing is excluded by default.

    The response is all or nothing: when more than `maxFiles` files match, or `content=true` and they
    hold more than `maxBytes` bytes, the request fails with 422 before any content is read.

    Args:
        path (str):
        recursive (bool | Unset):
        content (bool | Unset):
        patterns (str | Unset):
        exclude_dirs (str | Unset):
        exclude_hidden (bool | Unset):
        max_files (int | Unset):
        max_bytes (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Directory | ErrorResponse]
    """

    kwargs = _get_kwargs(
        path=path,
        recursive=recursive,
        content=content,
        patterns=patterns,
        exclude_dirs=exclude_dirs,
        exclude_hidden=exclude_hidden,
        max_files=max_files,
        max_bytes=max_bytes,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    path: str,
    *,
    client: Client,
    recursive: bool | Unset = UNSET,
    content: bool | Unset = UNSET,
    patterns: str | Unset = UNSET,
    exclude_dirs: str | Unset = UNSET,
    exclude_hidden: bool | Unset = UNSET,
    max_files: int | Unset = UNSET,
    max_bytes: int | Unset = UNSET,
) -> Directory | ErrorResponse | None:
    """Get directory tree

     List a directory. Without query parameters, `files` and `subdirectories` hold its direct children.

    With `recursive=true`, they hold every file and directory below the path (flat, with full paths).
    With `content=true`, each regular file (or symlink to one) also carries its `content` as UTF-8 text,
    like a JSON file read; other entries have no `content`. `patterns`, `excludeDirs` and
    `excludeHidden` select entries the same way as find, but nothing is excluded by default.

    The response is all or nothing: when more than `maxFiles` files match, or `content=true` and they
    hold more than `maxBytes` bytes, the request fails with 422 before any content is read.

    Args:
        path (str):
        recursive (bool | Unset):
        content (bool | Unset):
        patterns (str | Unset):
        exclude_dirs (str | Unset):
        exclude_hidden (bool | Unset):
        max_files (int | Unset):
        max_bytes (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Directory | ErrorResponse
    """

    return sync_detailed(
        path=path,
        client=client,
        recursive=recursive,
        content=content,
        patterns=patterns,
        exclude_dirs=exclude_dirs,
        exclude_hidden=exclude_hidden,
        max_files=max_files,
        max_bytes=max_bytes,
    ).parsed


async def asyncio_detailed(
    path: str,
    *,
    client: Client,
    recursive: bool | Unset = UNSET,
    content: bool | Unset = UNSET,
    patterns: str | Unset = UNSET,
    exclude_dirs: str | Unset = UNSET,
    exclude_hidden: bool | Unset = UNSET,
    max_files: int | Unset = UNSET,
    max_bytes: int | Unset = UNSET,
) -> Response[Directory | ErrorResponse]:
    """Get directory tree

     List a directory. Without query parameters, `files` and `subdirectories` hold its direct children.

    With `recursive=true`, they hold every file and directory below the path (flat, with full paths).
    With `content=true`, each regular file (or symlink to one) also carries its `content` as UTF-8 text,
    like a JSON file read; other entries have no `content`. `patterns`, `excludeDirs` and
    `excludeHidden` select entries the same way as find, but nothing is excluded by default.

    The response is all or nothing: when more than `maxFiles` files match, or `content=true` and they
    hold more than `maxBytes` bytes, the request fails with 422 before any content is read.

    Args:
        path (str):
        recursive (bool | Unset):
        content (bool | Unset):
        patterns (str | Unset):
        exclude_dirs (str | Unset):
        exclude_hidden (bool | Unset):
        max_files (int | Unset):
        max_bytes (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Directory | ErrorResponse]
    """

    kwargs = _get_kwargs(
        path=path,
        recursive=recursive,
        content=content,
        patterns=patterns,
        exclude_dirs=exclude_dirs,
        exclude_hidden=exclude_hidden,
        max_files=max_files,
        max_bytes=max_bytes,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    path: str,
    *,
    client: Client,
    recursive: bool | Unset = UNSET,
    content: bool | Unset = UNSET,
    patterns: str | Unset = UNSET,
    exclude_dirs: str | Unset = UNSET,
    exclude_hidden: bool | Unset = UNSET,
    max_files: int | Unset = UNSET,
    max_bytes: int | Unset = UNSET,
) -> Directory | ErrorResponse | None:
    """Get directory tree

     List a directory. Without query parameters, `files` and `subdirectories` hold its direct children.

    With `recursive=true`, they hold every file and directory below the path (flat, with full paths).
    With `content=true`, each regular file (or symlink to one) also carries its `content` as UTF-8 text,
    like a JSON file read; other entries have no `content`. `patterns`, `excludeDirs` and
    `excludeHidden` select entries the same way as find, but nothing is excluded by default.

    The response is all or nothing: when more than `maxFiles` files match, or `content=true` and they
    hold more than `maxBytes` bytes, the request fails with 422 before any content is read.

    Args:
        path (str):
        recursive (bool | Unset):
        content (bool | Unset):
        patterns (str | Unset):
        exclude_dirs (str | Unset):
        exclude_hidden (bool | Unset):
        max_files (int | Unset):
        max_bytes (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Directory | ErrorResponse
    """

    return (
        await asyncio_detailed(
            path=path,
            client=client,
            recursive=recursive,
            content=content,
            patterns=patterns,
            exclude_dirs=exclude_dirs,
            exclude_hidden=exclude_hidden,
            max_files=max_files,
            max_bytes=max_bytes,
        )
    ).parsed
