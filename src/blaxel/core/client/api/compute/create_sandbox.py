from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.sandbox import Sandbox
from ...models.sandbox_error import SandboxError
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: Sandbox,
    create_if_not_exist: bool | Unset = False,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["createIfNotExist"] = create_if_not_exist

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/sandboxes",
        "params": params,
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Sandbox | SandboxError | None:
    if response.status_code == 200:
        response_200 = Sandbox.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 401:
        response_401 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_401, response)
        return response_401

    if response.status_code == 403:
        response_403 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_403, response)
        return response_403

    if response.status_code == 409:
        response_409 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_409, response)
        return response_409

    if response.status_code == 500:
        response_500 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_500, response)
        return response_500

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[Sandbox | SandboxError]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    body: Sandbox,
    create_if_not_exist: bool | Unset = False,
) -> Response[Sandbox | SandboxError]:
    """Create sandbox

     Creates a new sandbox VM for secure AI code execution. Sandboxes automatically scale to zero when
    idle and resume instantly, preserving memory state including running processes and filesystem.

    Args:
        create_if_not_exist (bool | Unset):  Default: False.
        body (Sandbox): Lightweight virtual machine for secure AI code execution. Sandboxes resume
            from standby in under 25ms and automatically scale to zero after inactivity, preserving
            memory state including running processes and filesystem.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Sandbox | SandboxError]
    """

    kwargs = _get_kwargs(
        body=body,
        create_if_not_exist=create_if_not_exist,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    body: Sandbox,
    create_if_not_exist: bool | Unset = False,
) -> Sandbox | SandboxError | None:
    """Create sandbox

     Creates a new sandbox VM for secure AI code execution. Sandboxes automatically scale to zero when
    idle and resume instantly, preserving memory state including running processes and filesystem.

    Args:
        create_if_not_exist (bool | Unset):  Default: False.
        body (Sandbox): Lightweight virtual machine for secure AI code execution. Sandboxes resume
            from standby in under 25ms and automatically scale to zero after inactivity, preserving
            memory state including running processes and filesystem.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Sandbox | SandboxError
    """

    return sync_detailed(
        client=client,
        body=body,
        create_if_not_exist=create_if_not_exist,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    body: Sandbox,
    create_if_not_exist: bool | Unset = False,
) -> Response[Sandbox | SandboxError]:
    """Create sandbox

     Creates a new sandbox VM for secure AI code execution. Sandboxes automatically scale to zero when
    idle and resume instantly, preserving memory state including running processes and filesystem.

    Args:
        create_if_not_exist (bool | Unset):  Default: False.
        body (Sandbox): Lightweight virtual machine for secure AI code execution. Sandboxes resume
            from standby in under 25ms and automatically scale to zero after inactivity, preserving
            memory state including running processes and filesystem.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Sandbox | SandboxError]
    """

    kwargs = _get_kwargs(
        body=body,
        create_if_not_exist=create_if_not_exist,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    body: Sandbox,
    create_if_not_exist: bool | Unset = False,
) -> Sandbox | SandboxError | None:
    """Create sandbox

     Creates a new sandbox VM for secure AI code execution. Sandboxes automatically scale to zero when
    idle and resume instantly, preserving memory state including running processes and filesystem.

    Args:
        create_if_not_exist (bool | Unset):  Default: False.
        body (Sandbox): Lightweight virtual machine for secure AI code execution. Sandboxes resume
            from standby in under 25ms and automatically scale to zero after inactivity, preserving
            memory state including running processes and filesystem.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Sandbox | SandboxError
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            create_if_not_exist=create_if_not_exist,
        )
    ).parsed
