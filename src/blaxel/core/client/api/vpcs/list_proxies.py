from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.proxy import Proxy
from ...types import Response


def _get_kwargs(
    vpc_name: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/vpcs/{vpc_name}/proxies".format(
            vpc_name=quote(str(vpc_name), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> list[Proxy] | None:
    if response.status_code == 200:
        response_200 = []
        _response_200 = response.json()
        for response_200_item_data in _response_200:
            response_200_item = Proxy.from_dict(response_200_item_data)

            response_200.append(response_200_item)

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[list[Proxy]]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    vpc_name: str,
    *,
    client: Client,
) -> Response[list[Proxy]]:
    """List proxies of a VPC

     Lists the proxies of a VPC. The default VPC always lists one default proxy per region, even before
    it is deployed.

    Args:
        vpc_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[list[Proxy]]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    vpc_name: str,
    *,
    client: Client,
) -> list[Proxy] | None:
    """List proxies of a VPC

     Lists the proxies of a VPC. The default VPC always lists one default proxy per region, even before
    it is deployed.

    Args:
        vpc_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        list[Proxy]
    """

    return sync_detailed(
        vpc_name=vpc_name,
        client=client,
    ).parsed


async def asyncio_detailed(
    vpc_name: str,
    *,
    client: Client,
) -> Response[list[Proxy]]:
    """List proxies of a VPC

     Lists the proxies of a VPC. The default VPC always lists one default proxy per region, even before
    it is deployed.

    Args:
        vpc_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[list[Proxy]]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    vpc_name: str,
    *,
    client: Client,
) -> list[Proxy] | None:
    """List proxies of a VPC

     Lists the proxies of a VPC. The default VPC always lists one default proxy per region, even before
    it is deployed.

    Args:
        vpc_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        list[Proxy]
    """

    return (
        await asyncio_detailed(
            vpc_name=vpc_name,
            client=client,
        )
    ).parsed
