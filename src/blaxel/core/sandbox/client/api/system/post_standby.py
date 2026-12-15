from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.success_response import SuccessResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    force: bool | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["force"] = force

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/standby",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> ErrorResponse | SuccessResponse | None:
    if response.status_code == 202:
        response_202 = SuccessResponse.from_dict(response.json())

        return response_202

    if response.status_code == 409:
        response_409 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_409, response)
        return response_409

    if response.status_code == 501:
        response_501 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_501, response)
        return response_501

    if response.status_code == 503:
        response_503 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_503, response)
        return response_503

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[ErrorResponse | SuccessResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    force: bool | Unset = UNSET,
) -> Response[ErrorResponse | SuccessResponse]:
    """Put the sandbox in standby

     Asks the host to put the sandbox in standby right away instead of waiting for it to be idle.
    Returns 202 before the standby happens; the connection is closed and the sandbox pauses shortly
    after.
    Refused while a keepAlive process or an archive operation holds the sandbox awake, unless force is
    true.
    A 202 means the request was accepted, not that the standby happened: the host ignores it, without an
    error, when the sandbox started less than about 10 seconds ago, within 5 seconds of the sandbox's
    previous accepted request, past 10 requests per second (bursts of 20) per workspace on the host,
    while another standby, stop or delete is in progress, or during the backoff after failed standbys
    (10 seconds, doubling up to 5 minutes).
    An ignored sandbox still goes on standby once idle. Check that the sandbox status is STANDBY to
    confirm.

    Args:
        force (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | SuccessResponse]
    """

    kwargs = _get_kwargs(
        force=force,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    force: bool | Unset = UNSET,
) -> ErrorResponse | SuccessResponse | None:
    """Put the sandbox in standby

     Asks the host to put the sandbox in standby right away instead of waiting for it to be idle.
    Returns 202 before the standby happens; the connection is closed and the sandbox pauses shortly
    after.
    Refused while a keepAlive process or an archive operation holds the sandbox awake, unless force is
    true.
    A 202 means the request was accepted, not that the standby happened: the host ignores it, without an
    error, when the sandbox started less than about 10 seconds ago, within 5 seconds of the sandbox's
    previous accepted request, past 10 requests per second (bursts of 20) per workspace on the host,
    while another standby, stop or delete is in progress, or during the backoff after failed standbys
    (10 seconds, doubling up to 5 minutes).
    An ignored sandbox still goes on standby once idle. Check that the sandbox status is STANDBY to
    confirm.

    Args:
        force (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | SuccessResponse
    """

    return sync_detailed(
        client=client,
        force=force,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    force: bool | Unset = UNSET,
) -> Response[ErrorResponse | SuccessResponse]:
    """Put the sandbox in standby

     Asks the host to put the sandbox in standby right away instead of waiting for it to be idle.
    Returns 202 before the standby happens; the connection is closed and the sandbox pauses shortly
    after.
    Refused while a keepAlive process or an archive operation holds the sandbox awake, unless force is
    true.
    A 202 means the request was accepted, not that the standby happened: the host ignores it, without an
    error, when the sandbox started less than about 10 seconds ago, within 5 seconds of the sandbox's
    previous accepted request, past 10 requests per second (bursts of 20) per workspace on the host,
    while another standby, stop or delete is in progress, or during the backoff after failed standbys
    (10 seconds, doubling up to 5 minutes).
    An ignored sandbox still goes on standby once idle. Check that the sandbox status is STANDBY to
    confirm.

    Args:
        force (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | SuccessResponse]
    """

    kwargs = _get_kwargs(
        force=force,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    force: bool | Unset = UNSET,
) -> ErrorResponse | SuccessResponse | None:
    """Put the sandbox in standby

     Asks the host to put the sandbox in standby right away instead of waiting for it to be idle.
    Returns 202 before the standby happens; the connection is closed and the sandbox pauses shortly
    after.
    Refused while a keepAlive process or an archive operation holds the sandbox awake, unless force is
    true.
    A 202 means the request was accepted, not that the standby happened: the host ignores it, without an
    error, when the sandbox started less than about 10 seconds ago, within 5 seconds of the sandbox's
    previous accepted request, past 10 requests per second (bursts of 20) per workspace on the host,
    while another standby, stop or delete is in progress, or during the backoff after failed standbys
    (10 seconds, doubling up to 5 minutes).
    An ignored sandbox still goes on standby once idle. Check that the sandbox status is STANDBY to
    confirm.

    Args:
        force (bool | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | SuccessResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            force=force,
        )
    ).parsed
