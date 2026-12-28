from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.kms import KMS
from ...types import Response


def _get_kwargs(
    kms_name: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/kms/{kms_name}".format(
            kms_name=quote(str(kms_name), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> KMS | None:
    if response.status_code == 200:
        response_200 = KMS.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[KMS]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    kms_name: str,
    *,
    client: Client,
) -> Response[KMS]:
    """Delete KMS

     Deletes a KMS. It is refused while a secret is still stored with it, or while it is attached to a
    proxy.

    Args:
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[KMS]
    """

    kwargs = _get_kwargs(
        kms_name=kms_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    kms_name: str,
    *,
    client: Client,
) -> KMS | None:
    """Delete KMS

     Deletes a KMS. It is refused while a secret is still stored with it, or while it is attached to a
    proxy.

    Args:
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        KMS
    """

    return sync_detailed(
        kms_name=kms_name,
        client=client,
    ).parsed


async def asyncio_detailed(
    kms_name: str,
    *,
    client: Client,
) -> Response[KMS]:
    """Delete KMS

     Deletes a KMS. It is refused while a secret is still stored with it, or while it is attached to a
    proxy.

    Args:
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[KMS]
    """

    kwargs = _get_kwargs(
        kms_name=kms_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    kms_name: str,
    *,
    client: Client,
) -> KMS | None:
    """Delete KMS

     Deletes a KMS. It is refused while a secret is still stored with it, or while it is attached to a
    proxy.

    Args:
        kms_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        KMS
    """

    return (
        await asyncio_detailed(
            kms_name=kms_name,
            client=client,
        )
    ).parsed
