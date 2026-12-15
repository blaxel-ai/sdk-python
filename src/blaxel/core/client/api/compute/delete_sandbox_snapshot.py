from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...types import Response


def _get_kwargs(
    sandbox_name: str,
    snapshot_id: str,
) -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/sandboxes/{sandbox_name}/snapshots/{snapshot_id}".format(
            sandbox_name=quote(str(sandbox_name), safe=""),
            snapshot_id=quote(str(snapshot_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Any | Error | None:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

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


def _build_response(*, client: Client, response: httpx.Response) -> Response[Any | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    sandbox_name: str,
    snapshot_id: str,
    *,
    client: Client,
) -> Response[Any | Error]:
    """Delete sandbox snapshot

     Deletes a snapshot of a sandbox, addressed by its name among that sandbox's snapshots (or by its
    ID).

    Args:
        sandbox_name (str):
        snapshot_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        snapshot_id=snapshot_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    sandbox_name: str,
    snapshot_id: str,
    *,
    client: Client,
) -> Any | Error | None:
    """Delete sandbox snapshot

     Deletes a snapshot of a sandbox, addressed by its name among that sandbox's snapshots (or by its
    ID).

    Args:
        sandbox_name (str):
        snapshot_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error
    """

    return sync_detailed(
        sandbox_name=sandbox_name,
        snapshot_id=snapshot_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    sandbox_name: str,
    snapshot_id: str,
    *,
    client: Client,
) -> Response[Any | Error]:
    """Delete sandbox snapshot

     Deletes a snapshot of a sandbox, addressed by its name among that sandbox's snapshots (or by its
    ID).

    Args:
        sandbox_name (str):
        snapshot_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        snapshot_id=snapshot_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    sandbox_name: str,
    snapshot_id: str,
    *,
    client: Client,
) -> Any | Error | None:
    """Delete sandbox snapshot

     Deletes a snapshot of a sandbox, addressed by its name among that sandbox's snapshots (or by its
    ID).

    Args:
        sandbox_name (str):
        snapshot_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error
    """

    return (
        await asyncio_detailed(
            sandbox_name=sandbox_name,
            snapshot_id=snapshot_id,
            client=client,
        )
    ).parsed
