from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.sandbox_schedule_entry import SandboxScheduleEntry
from ...types import Response


def _get_kwargs(
    sandbox_name: str,
    schedule_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/sandboxes/{sandbox_name}/schedules/{schedule_id}".format(
            sandbox_name=quote(str(sandbox_name), safe=""),
            schedule_id=quote(str(schedule_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> SandboxScheduleEntry | None:
    if response.status_code == 200:
        response_200 = SandboxScheduleEntry.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[SandboxScheduleEntry]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    sandbox_name: str,
    schedule_id: str,
    *,
    client: Client,
) -> Response[SandboxScheduleEntry]:
    """Delete Sandbox Schedule

     Deletes a Sandbox Schedule by id.

    Args:
        sandbox_name (str):
        schedule_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SandboxScheduleEntry]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        schedule_id=schedule_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    sandbox_name: str,
    schedule_id: str,
    *,
    client: Client,
) -> SandboxScheduleEntry | None:
    """Delete Sandbox Schedule

     Deletes a Sandbox Schedule by id.

    Args:
        sandbox_name (str):
        schedule_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SandboxScheduleEntry
    """

    return sync_detailed(
        sandbox_name=sandbox_name,
        schedule_id=schedule_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    sandbox_name: str,
    schedule_id: str,
    *,
    client: Client,
) -> Response[SandboxScheduleEntry]:
    """Delete Sandbox Schedule

     Deletes a Sandbox Schedule by id.

    Args:
        sandbox_name (str):
        schedule_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SandboxScheduleEntry]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        schedule_id=schedule_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    sandbox_name: str,
    schedule_id: str,
    *,
    client: Client,
) -> SandboxScheduleEntry | None:
    """Delete Sandbox Schedule

     Deletes a Sandbox Schedule by id.

    Args:
        sandbox_name (str):
        schedule_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SandboxScheduleEntry
    """

    return (
        await asyncio_detailed(
            sandbox_name=sandbox_name,
            schedule_id=schedule_id,
            client=client,
        )
    ).parsed
