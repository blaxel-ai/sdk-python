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
    kms_name: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/vpcs/{vpc_name}/proxies/{proxy_name}/kms/{kms_name}".format(
            vpc_name=quote(str(vpc_name), safe=""),
            proxy_name=quote(str(proxy_name), safe=""),
            kms_name=quote(str(kms_name), safe=""),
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
    kms_name: str,
    *,
    client: Client,
) -> Response[Proxy]:
    """Attach a KMS to a proxy

     Attaches a KMS of the workspace to the proxy. A proxy decrypts secrets only with the KMS attached to
    it. The default proxy of a region always has the default KMS, and a proxy you create starts with
    none. Attaching a KMS already attached changes nothing. A proxy has at most 5 KMS. This call takes
    its own permission, kms:attach, which creating a proxy does not give.

    Args:
        vpc_name (str):
        proxy_name (str):
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
        kms_name=kms_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    vpc_name: str,
    proxy_name: str,
    kms_name: str,
    *,
    client: Client,
) -> Proxy | None:
    """Attach a KMS to a proxy

     Attaches a KMS of the workspace to the proxy. A proxy decrypts secrets only with the KMS attached to
    it. The default proxy of a region always has the default KMS, and a proxy you create starts with
    none. Attaching a KMS already attached changes nothing. A proxy has at most 5 KMS. This call takes
    its own permission, kms:attach, which creating a proxy does not give.

    Args:
        vpc_name (str):
        proxy_name (str):
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Proxy
    """

    return sync_detailed(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
        kms_name=kms_name,
        client=client,
    ).parsed


async def asyncio_detailed(
    vpc_name: str,
    proxy_name: str,
    kms_name: str,
    *,
    client: Client,
) -> Response[Proxy]:
    """Attach a KMS to a proxy

     Attaches a KMS of the workspace to the proxy. A proxy decrypts secrets only with the KMS attached to
    it. The default proxy of a region always has the default KMS, and a proxy you create starts with
    none. Attaching a KMS already attached changes nothing. A proxy has at most 5 KMS. This call takes
    its own permission, kms:attach, which creating a proxy does not give.

    Args:
        vpc_name (str):
        proxy_name (str):
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Proxy]
    """

    kwargs = _get_kwargs(
        vpc_name=vpc_name,
        proxy_name=proxy_name,
        kms_name=kms_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    vpc_name: str,
    proxy_name: str,
    kms_name: str,
    *,
    client: Client,
) -> Proxy | None:
    """Attach a KMS to a proxy

     Attaches a KMS of the workspace to the proxy. A proxy decrypts secrets only with the KMS attached to
    it. The default proxy of a region always has the default KMS, and a proxy you create starts with
    none. Attaching a KMS already attached changes nothing. A proxy has at most 5 KMS. This call takes
    its own permission, kms:attach, which creating a proxy does not give.

    Args:
        vpc_name (str):
        proxy_name (str):
        kms_name (str):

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
            kms_name=kms_name,
            client=client,
        )
    ).parsed
