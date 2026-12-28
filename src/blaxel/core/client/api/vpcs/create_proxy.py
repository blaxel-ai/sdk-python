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
    *,
    body: Proxy,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/vpcs/{vpc_name}/proxies".format(
            vpc_name=quote(str(vpc_name), safe=""),
        ),
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Proxy | None:
    if response.status_code == 200:
        response_200 = Proxy.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[Proxy]:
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
    body: Proxy,
) -> Response[Proxy]:
    """Create a proxy

     Creates a proxy in a VPC, in one region.

    Args:
        vpc_name (str):
        body (Proxy): Dedicated agent proxy of a VPC, in one region. It injects workspace secrets
            into the outbound requests of the sandboxes that use it. Every region of the default VPC
            has a default proxy, named default-<region>, listed even before it is deployed. Its status
            is DEACTIVATED until a deploy is requested, while the workspace turns its proxies off
            (workspace setting runtime.sandbox.proxyMode "off") and once it is reset (until it is
            deployed again), DEPLOYING while it starts, DEPLOYED once it runs, FAILED when it could
            not be started or stopped running (deploy it again), DELETING while it is being deleted. A
            DEPLOYED proxy with upgradeAvailable runs an older version of the proxy than the one
            deployed today: upgrade it to restart it on the current version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    vpc_name: str,
    *,
    client: Client,
    body: Proxy,
) -> Proxy | None:
    """Create a proxy

     Creates a proxy in a VPC, in one region.

    Args:
        vpc_name (str):
        body (Proxy): Dedicated agent proxy of a VPC, in one region. It injects workspace secrets
            into the outbound requests of the sandboxes that use it. Every region of the default VPC
            has a default proxy, named default-<region>, listed even before it is deployed. Its status
            is DEACTIVATED until a deploy is requested, while the workspace turns its proxies off
            (workspace setting runtime.sandbox.proxyMode "off") and once it is reset (until it is
            deployed again), DEPLOYING while it starts, DEPLOYED once it runs, FAILED when it could
            not be started or stopped running (deploy it again), DELETING while it is being deleted. A
            DEPLOYED proxy with upgradeAvailable runs an older version of the proxy than the one
            deployed today: upgrade it to restart it on the current version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Proxy
    """

    return sync_detailed(
        vpc_name=vpc_name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    vpc_name: str,
    *,
    client: Client,
    body: Proxy,
) -> Response[Proxy]:
    """Create a proxy

     Creates a proxy in a VPC, in one region.

    Args:
        vpc_name (str):
        body (Proxy): Dedicated agent proxy of a VPC, in one region. It injects workspace secrets
            into the outbound requests of the sandboxes that use it. Every region of the default VPC
            has a default proxy, named default-<region>, listed even before it is deployed. Its status
            is DEACTIVATED until a deploy is requested, while the workspace turns its proxies off
            (workspace setting runtime.sandbox.proxyMode "off") and once it is reset (until it is
            deployed again), DEPLOYING while it starts, DEPLOYED once it runs, FAILED when it could
            not be started or stopped running (deploy it again), DELETING while it is being deleted. A
            DEPLOYED proxy with upgradeAvailable runs an older version of the proxy than the one
            deployed today: upgrade it to restart it on the current version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    vpc_name: str,
    *,
    client: Client,
    body: Proxy,
) -> Proxy | None:
    """Create a proxy

     Creates a proxy in a VPC, in one region.

    Args:
        vpc_name (str):
        body (Proxy): Dedicated agent proxy of a VPC, in one region. It injects workspace secrets
            into the outbound requests of the sandboxes that use it. Every region of the default VPC
            has a default proxy, named default-<region>, listed even before it is deployed. Its status
            is DEACTIVATED until a deploy is requested, while the workspace turns its proxies off
            (workspace setting runtime.sandbox.proxyMode "off") and once it is reset (until it is
            deployed again), DEPLOYING while it starts, DEPLOYED once it runs, FAILED when it could
            not be started or stopped running (deploy it again), DELETING while it is being deleted. A
            DEPLOYED proxy with upgradeAvailable runs an older version of the proxy than the one
            deployed today: upgrade it to restart it on the current version.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Proxy
    """

    return (
        await asyncio_detailed(
            vpc_name=vpc_name,
            client=client,
            body=body,
        )
    ).parsed
