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
    proxy_name: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/vpcs/{vpc_name}/proxies/{proxy_name}/reset".format(
            vpc_name=quote(str(vpc_name), safe=""),
            proxy_name=quote(str(proxy_name), safe=""),
        ),
    }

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
    proxy_name: str,
    *,
    client: Client,
) -> Response[Proxy]:
    """Reset (stop) a proxy

     Stops one proxy now. Its workload is removed, which drops everything it holds in memory (decrypted
    secret values, cached credentials, open connections), and the proxy is kept with its settings,
    DEACTIVATED. It stays stopped until it is deployed again by hand with the deploy call. The
    workspace's proxy mode and the sandboxes that use it do not start it again, and their requests
    through it fail until then. A proxy never deployed answers 409, one being deleted 409. When the
    proxy could not be stopped yet the call answers 409 RESOURCE_BUSY and the proxy is not reset. Send
    the reset again.

    Args:
        vpc_name (str):
        proxy_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    vpc_name: str,
    proxy_name: str,
    *,
    client: Client,
) -> Proxy | None:
    """Reset (stop) a proxy

     Stops one proxy now. Its workload is removed, which drops everything it holds in memory (decrypted
    secret values, cached credentials, open connections), and the proxy is kept with its settings,
    DEACTIVATED. It stays stopped until it is deployed again by hand with the deploy call. The
    workspace's proxy mode and the sandboxes that use it do not start it again, and their requests
    through it fail until then. A proxy never deployed answers 409, one being deleted 409. When the
    proxy could not be stopped yet the call answers 409 RESOURCE_BUSY and the proxy is not reset. Send
    the reset again.

    Args:
        vpc_name (str):
        proxy_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Proxy
    """

    return sync_detailed(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
        client=client,
    ).parsed


async def asyncio_detailed(
    vpc_name: str,
    proxy_name: str,
    *,
    client: Client,
) -> Response[Proxy]:
    """Reset (stop) a proxy

     Stops one proxy now. Its workload is removed, which drops everything it holds in memory (decrypted
    secret values, cached credentials, open connections), and the proxy is kept with its settings,
    DEACTIVATED. It stays stopped until it is deployed again by hand with the deploy call. The
    workspace's proxy mode and the sandboxes that use it do not start it again, and their requests
    through it fail until then. A proxy never deployed answers 409, one being deleted 409. When the
    proxy could not be stopped yet the call answers 409 RESOURCE_BUSY and the proxy is not reset. Send
    the reset again.

    Args:
        vpc_name (str):
        proxy_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    vpc_name: str,
    proxy_name: str,
    *,
    client: Client,
) -> Proxy | None:
    """Reset (stop) a proxy

     Stops one proxy now. Its workload is removed, which drops everything it holds in memory (decrypted
    secret values, cached credentials, open connections), and the proxy is kept with its settings,
    DEACTIVATED. It stays stopped until it is deployed again by hand with the deploy call. The
    workspace's proxy mode and the sandboxes that use it do not start it again, and their requests
    through it fail until then. A proxy never deployed answers 409, one being deleted 409. When the
    proxy could not be stopped yet the call answers 409 RESOURCE_BUSY and the proxy is not reset. Send
    the reset again.

    Args:
        vpc_name (str):
        proxy_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Proxy
    """

    return (
        await asyncio_detailed(
            vpc_name=vpc_name,
            proxy_name=proxy_name,
            client=client,
        )
    ).parsed
