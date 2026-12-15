from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.success_response import SuccessResponse
from ...types import Response


def _get_kwargs() -> dict[str, Any]:
    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/resume",
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> SuccessResponse | None:
    if response.status_code == 200:
        response_200 = SuccessResponse.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[SuccessResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
) -> Response[SuccessResponse]:
    """Resume the sandbox

     Wakes a sandbox in standby: like any request, it resumes the sandbox before it is answered.
    Answers right away when the sandbox is already running.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SuccessResponse]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
) -> SuccessResponse | None:
    """Resume the sandbox

     Wakes a sandbox in standby: like any request, it resumes the sandbox before it is answered.
    Answers right away when the sandbox is already running.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SuccessResponse
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
) -> Response[SuccessResponse]:
    """Resume the sandbox

     Wakes a sandbox in standby: like any request, it resumes the sandbox before it is answered.
    Answers right away when the sandbox is already running.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SuccessResponse]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
) -> SuccessResponse | None:
    """Resume the sandbox

     Wakes a sandbox in standby: like any request, it resumes the sandbox before it is answered.
    Answers right away when the sandbox is already running.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SuccessResponse
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
