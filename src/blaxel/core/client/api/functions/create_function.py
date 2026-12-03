from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.function import Function
from ...types import Response


def _get_kwargs(
    *,
    body: Function,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/functions",
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Error | Function | None:
    if response.status_code == 200:
        response_200 = Function.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 401:
        response_401 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_401, response)
        return response_401

    if response.status_code == 403:
        response_403 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_403, response)
        return response_403

    if response.status_code == 409:
        response_409 = errors.parse_error(response, Error.from_dict)

        errors.retain_response(response_409, response)
        return response_409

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
    *,
    client: Client,
    body: Function,
) -> Response[Error | Function]:
    """Create MCP server

     Creates a new MCP server function deployment. The function will expose tools via the Model Context
    Protocol that can be used by AI agents. Supports streamable HTTP transport.

    Args:
        body (Function): MCP server deployment that exposes tools for AI agents via the Model
            Context Protocol (MCP). Deployed as a serverless auto-scaling endpoint using streamable
            HTTP transport.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | Function]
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
    body: Function,
) -> Error | Function | None:
    """Create MCP server

     Creates a new MCP server function deployment. The function will expose tools via the Model Context
    Protocol that can be used by AI agents. Supports streamable HTTP transport.

    Args:
        body (Function): MCP server deployment that exposes tools for AI agents via the Model
            Context Protocol (MCP). Deployed as a serverless auto-scaling endpoint using streamable
            HTTP transport.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | Function
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    body: Function,
) -> Response[Error | Function]:
    """Create MCP server

     Creates a new MCP server function deployment. The function will expose tools via the Model Context
    Protocol that can be used by AI agents. Supports streamable HTTP transport.

    Args:
        body (Function): MCP server deployment that exposes tools for AI agents via the Model
            Context Protocol (MCP). Deployed as a serverless auto-scaling endpoint using streamable
            HTTP transport.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | Function]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    body: Function,
) -> Error | Function | None:
    """Create MCP server

     Creates a new MCP server function deployment. The function will expose tools via the Model Context
    Protocol that can be used by AI agents. Supports streamable HTTP transport.

    Args:
        body (Function): MCP server deployment that exposes tools for AI agents via the Model
            Context Protocol (MCP). Deployed as a serverless auto-scaling endpoint using streamable
            HTTP transport.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | Function
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
