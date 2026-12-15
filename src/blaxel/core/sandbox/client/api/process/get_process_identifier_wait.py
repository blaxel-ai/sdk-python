from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.process_response import ProcessResponse
from ...types import UNSET, Response, Unset


def _get_kwargs(
    identifier: str,
    *,
    timeout: int | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["timeout"] = timeout

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/process/{identifier}/wait".format(
            identifier=quote(str(identifier), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> ErrorResponse | ProcessResponse | None:
    if response.status_code == 200:
        response_200 = ProcessResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 404:
        response_404 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_404, response)
        return response_404

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[ErrorResponse | ProcessResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    identifier: str,
    *,
    client: Client,
    timeout: int | Unset = UNSET,
) -> Response[ErrorResponse | ProcessResponse]:
    """Wait for a process to finish

     Hold the request until the process is over for good (no restart to come) or the timeout expires,
    then return the process like GET /process/{identifier}. A process still running after the timeout
    comes back with status running: call again. Replaces polling GET /process/{identifier}.

    Args:
        identifier (str):
        timeout (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | ProcessResponse]
    """

    kwargs = _get_kwargs(
        identifier=identifier,
        timeout=timeout,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    identifier: str,
    *,
    client: Client,
    timeout: int | Unset = UNSET,
) -> ErrorResponse | ProcessResponse | None:
    """Wait for a process to finish

     Hold the request until the process is over for good (no restart to come) or the timeout expires,
    then return the process like GET /process/{identifier}. A process still running after the timeout
    comes back with status running: call again. Replaces polling GET /process/{identifier}.

    Args:
        identifier (str):
        timeout (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | ProcessResponse
    """

    return sync_detailed(
        identifier=identifier,
        client=client,
        timeout=timeout,
    ).parsed


async def asyncio_detailed(
    identifier: str,
    *,
    client: Client,
    timeout: int | Unset = UNSET,
) -> Response[ErrorResponse | ProcessResponse]:
    """Wait for a process to finish

     Hold the request until the process is over for good (no restart to come) or the timeout expires,
    then return the process like GET /process/{identifier}. A process still running after the timeout
    comes back with status running: call again. Replaces polling GET /process/{identifier}.

    Args:
        identifier (str):
        timeout (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | ProcessResponse]
    """

    kwargs = _get_kwargs(
        identifier=identifier,
        timeout=timeout,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    identifier: str,
    *,
    client: Client,
    timeout: int | Unset = UNSET,
) -> ErrorResponse | ProcessResponse | None:
    """Wait for a process to finish

     Hold the request until the process is over for good (no restart to come) or the timeout expires,
    then return the process like GET /process/{identifier}. A process still running after the timeout
    comes back with status running: call again. Replaces polling GET /process/{identifier}.

    Args:
        identifier (str):
        timeout (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | ProcessResponse
    """

    return (
        await asyncio_detailed(
            identifier=identifier,
            client=client,
            timeout=timeout,
        )
    ).parsed
