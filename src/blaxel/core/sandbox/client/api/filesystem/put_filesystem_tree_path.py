from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.directory import Directory
from ...models.error_response import ErrorResponse
from ...models.tree_request import TreeRequest
from ...types import Response


def _get_kwargs(
    path: str,
    *,
    body: TreeRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/filesystem/tree/{path}".format(
            path=quote(str(path), safe=""),
        ),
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
    body: TreeRequest,
) -> Response[Directory | ErrorResponse]:
    """Create or update directory tree

     Create or update multiple files within a directory tree structure. Idempotent: existing files are
    overwritten, so retrying the same request is safe.

    Args:
        path (str):
        body (TreeRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Directory | ErrorResponse]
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
    body: TreeRequest,
) -> Directory | ErrorResponse | None:
    """Create or update directory tree

     Create or update multiple files within a directory tree structure. Idempotent: existing files are
    overwritten, so retrying the same request is safe.

    Args:
        path (str):
        body (TreeRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Directory | ErrorResponse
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
    body: TreeRequest,
) -> Response[Directory | ErrorResponse]:
    """Create or update directory tree

     Create or update multiple files within a directory tree structure. Idempotent: existing files are
    overwritten, so retrying the same request is safe.

    Args:
        path (str):
        body (TreeRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Directory | ErrorResponse]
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
    body: TreeRequest,
) -> Directory | ErrorResponse | None:
    """Create or update directory tree

     Create or update multiple files within a directory tree structure. Idempotent: existing files are
    overwritten, so retrying the same request is safe.

    Args:
        path (str):
        body (TreeRequest):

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
            body=body,
        )
    ).parsed
