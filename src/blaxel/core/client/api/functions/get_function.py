from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.function import Function
from ...types import UNSET, Response, Unset


def _get_kwargs(
    function_name: str,
    *,
    show_secrets: bool | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["show_secrets"] = show_secrets

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/functions/{function_name}".format(
            function_name=quote(str(function_name), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Error | Function | None:
    if response.status_code == 200:
        response_200 = Function.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_401, response)
        return response_401

    if response.status_code == 403:
        response_403 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_403, response)
        return response_403

    if response.status_code == 404:
        response_404 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_404, response)
        return response_404

    if response.status_code == 500:
        response_500 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_500, response)
        return response_500

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[Error | Function]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    function_name: str,
    *,
    client: Client,
    show_secrets: bool | Unset = UNSET,
) -> Response[Error | Function]:
    """Get MCP server

     Returns detailed information about an MCP server function including its deployment status, available
    tools, transport configuration, and endpoint URL.

    Args:
        function_name (str):
        show_secrets (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | Function]
    """

    kwargs = _get_kwargs(
        function_name=function_name,
        show_secrets=show_secrets,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    function_name: str,
    *,
    client: Client,
    show_secrets: bool | Unset = UNSET,
) -> Error | Function | None:
    """Get MCP server

     Returns detailed information about an MCP server function including its deployment status, available
    tools, transport configuration, and endpoint URL.

    Args:
        function_name (str):
        show_secrets (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | Function
    """

    return sync_detailed(
        function_name=function_name,
        client=client,
        show_secrets=show_secrets,
    ).parsed


async def asyncio_detailed(
    function_name: str,
    *,
    client: Client,
    show_secrets: bool | Unset = UNSET,
) -> Response[Error | Function]:
    """Get MCP server

     Returns detailed information about an MCP server function including its deployment status, available
    tools, transport configuration, and endpoint URL.

    Args:
        function_name (str):
        show_secrets (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | Function]
    """

    kwargs = _get_kwargs(
        function_name=function_name,
        show_secrets=show_secrets,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    function_name: str,
    *,
    client: Client,
    show_secrets: bool | Unset = UNSET,
) -> Error | Function | None:
    """Get MCP server

     Returns detailed information about an MCP server function including its deployment status, available
    tools, transport configuration, and endpoint URL.

    Args:
        function_name (str):
        show_secrets (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | Function
    """

    return (
        await asyncio_detailed(
            function_name=function_name,
            client=client,
            show_secrets=show_secrets,
        )
    ).parsed
