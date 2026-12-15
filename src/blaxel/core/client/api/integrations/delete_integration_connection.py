from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.integration_connection import IntegrationConnection
from ...types import Response


def _get_kwargs(
    connection_name: str,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/integrations/connections/{connection_name}".format(
            connection_name=quote(str(connection_name), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | IntegrationConnection | None:
    if response.status_code == 200:
        response_200 = IntegrationConnection.from_dict(response.json())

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


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[Error | IntegrationConnection]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    connection_name: str,
    *,
    client: Client,
) -> Response[Error | IntegrationConnection]:
    """Delete integration connection

     Permanently deletes an integration connection. Any resources using this connection will lose access
    to the external service.

    Args:
        connection_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | IntegrationConnection]
    """

    kwargs = _get_kwargs(
        connection_name=connection_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    connection_name: str,
    *,
    client: Client,
) -> Error | IntegrationConnection | None:
    """Delete integration connection

     Permanently deletes an integration connection. Any resources using this connection will lose access
    to the external service.

    Args:
        connection_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | IntegrationConnection
    """

    return sync_detailed(
        connection_name=connection_name,
        client=client,
    ).parsed


async def asyncio_detailed(
    connection_name: str,
    *,
    client: Client,
) -> Response[Error | IntegrationConnection]:
    """Delete integration connection

     Permanently deletes an integration connection. Any resources using this connection will lose access
    to the external service.

    Args:
        connection_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | IntegrationConnection]
    """

    kwargs = _get_kwargs(
        connection_name=connection_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    connection_name: str,
    *,
    client: Client,
) -> Error | IntegrationConnection | None:
    """Delete integration connection

     Permanently deletes an integration connection. Any resources using this connection will lose access
    to the external service.

    Args:
        connection_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | IntegrationConnection
    """

    return (
        await asyncio_detailed(
            connection_name=connection_name,
            client=client,
        )
    ).parsed
