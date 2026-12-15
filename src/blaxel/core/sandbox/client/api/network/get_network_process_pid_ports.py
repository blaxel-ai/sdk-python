from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.get_network_process_pid_ports_response_200 import (
    GetNetworkProcessPidPortsResponse200,
)
from ...types import Response


def _get_kwargs(
    pid: int,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/network/process/{pid}/ports".format(
            pid=quote(str(pid), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> ErrorResponse | GetNetworkProcessPidPortsResponse200 | None:
    if response.status_code == 200:
        response_200 = GetNetworkProcessPidPortsResponse200.from_dict(response.json())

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
) -> Response[ErrorResponse | GetNetworkProcessPidPortsResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    pid: int,
    *,
    client: Client,
) -> Response[ErrorResponse | GetNetworkProcessPidPortsResponse200]:
    """Get open ports for a process

     Get a list of all open ports for a process

    Args:
        pid (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | GetNetworkProcessPidPortsResponse200]
    """

    kwargs = _get_kwargs(
        pid=pid,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    pid: int,
    *,
    client: Client,
) -> ErrorResponse | GetNetworkProcessPidPortsResponse200 | None:
    """Get open ports for a process

     Get a list of all open ports for a process

    Args:
        pid (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | GetNetworkProcessPidPortsResponse200
    """

    return sync_detailed(
        pid=pid,
        client=client,
    ).parsed


async def asyncio_detailed(
    pid: int,
    *,
    client: Client,
) -> Response[ErrorResponse | GetNetworkProcessPidPortsResponse200]:
    """Get open ports for a process

     Get a list of all open ports for a process

    Args:
        pid (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | GetNetworkProcessPidPortsResponse200]
    """

    kwargs = _get_kwargs(
        pid=pid,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    pid: int,
    *,
    client: Client,
) -> ErrorResponse | GetNetworkProcessPidPortsResponse200 | None:
    """Get open ports for a process

     Get a list of all open ports for a process

    Args:
        pid (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | GetNetworkProcessPidPortsResponse200
    """

    return (
        await asyncio_detailed(
            pid=pid,
            client=client,
        )
    ).parsed
