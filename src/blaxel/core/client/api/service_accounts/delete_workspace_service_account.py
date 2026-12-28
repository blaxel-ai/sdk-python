from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.delete_workspace_service_account_response_200 import (
    DeleteWorkspaceServiceAccountResponse200,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    client_id: str,
    *,
    cascade: bool | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["cascade"] = cascade

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/service_accounts/{client_id}".format(
            client_id=quote(str(client_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> DeleteWorkspaceServiceAccountResponse200 | None:
    if response.status_code == 200:
        response_200 = DeleteWorkspaceServiceAccountResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[DeleteWorkspaceServiceAccountResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    client_id: str,
    *,
    client: Client,
    cascade: bool | Unset = UNSET,
) -> Response[DeleteWorkspaceServiceAccountResponse200]:
    """Delete service account

     Permanently deletes a service account and invalidates all its credentials. Any systems using this
    service account will lose access immediately.

    Args:
        client_id (str):
        cascade (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteWorkspaceServiceAccountResponse200]
    """

    kwargs = _get_kwargs(
        client_id=client_id,
        cascade=cascade,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    client_id: str,
    *,
    client: Client,
    cascade: bool | Unset = UNSET,
) -> DeleteWorkspaceServiceAccountResponse200 | None:
    """Delete service account

     Permanently deletes a service account and invalidates all its credentials. Any systems using this
    service account will lose access immediately.

    Args:
        client_id (str):
        cascade (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteWorkspaceServiceAccountResponse200
    """

    return sync_detailed(
        client_id=client_id,
        client=client,
        cascade=cascade,
    ).parsed


async def asyncio_detailed(
    client_id: str,
    *,
    client: Client,
    cascade: bool | Unset = UNSET,
) -> Response[DeleteWorkspaceServiceAccountResponse200]:
    """Delete service account

     Permanently deletes a service account and invalidates all its credentials. Any systems using this
    service account will lose access immediately.

    Args:
        client_id (str):
        cascade (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteWorkspaceServiceAccountResponse200]
    """

    kwargs = _get_kwargs(
        client_id=client_id,
        cascade=cascade,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    client_id: str,
    *,
    client: Client,
    cascade: bool | Unset = UNSET,
) -> DeleteWorkspaceServiceAccountResponse200 | None:
    """Delete service account

     Permanently deletes a service account and invalidates all its credentials. Any systems using this
    service account will lose access immediately.

    Args:
        client_id (str):
        cascade (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteWorkspaceServiceAccountResponse200
    """

    return (
        await asyncio_detailed(
            client_id=client_id,
            client=client,
            cascade=cascade,
        )
    ).parsed
