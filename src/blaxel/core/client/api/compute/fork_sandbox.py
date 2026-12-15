from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.sandbox_error import SandboxError
from ...models.sandbox_fork_request import SandboxForkRequest
from ...models.sandbox_fork_response import SandboxForkResponse
from ...types import Response


def _get_kwargs(
    sandbox_name: str,
    *,
    body: SandboxForkRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/sandboxes/{sandbox_name}/fork".format(
            sandbox_name=quote(str(sandbox_name), safe=""),
        ),
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> SandboxError | SandboxForkResponse | None:
    if response.status_code == 200:
        response_200 = SandboxForkResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 404:
        response_404 = errors.parse_error(response, SandboxError.from_dict)

        errors.retain_response(response_404, response)
        return response_404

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
) -> Response[SandboxError | SandboxForkResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    sandbox_name: str,
    *,
    client: Client,
    body: SandboxForkRequest,
) -> Response[SandboxError | SandboxForkResponse]:
    """Fork sandbox

     Forks a sandbox into a new sandbox or application. When forking to a sandbox, the target must not
    already exist (409 if it does). When forking to an application, a new revision is added if the app
    already exists, or a new application is created. With no snapshotId, a fork to a sandbox copies the
    source sandbox's live state directly and no snapshot is persisted, while a fork to an application
    takes a snapshot its revision then references. This is a WIP endpoint — the full implementation
    depends on the execution plane.

    Args:
        sandbox_name (str):
        body (SandboxForkRequest): Request body for forking a sandbox into an application. Creates
            a new application or adds a canary revision to an existing one.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SandboxError | SandboxForkResponse]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    sandbox_name: str,
    *,
    client: Client,
    body: SandboxForkRequest,
) -> SandboxError | SandboxForkResponse | None:
    """Fork sandbox

     Forks a sandbox into a new sandbox or application. When forking to a sandbox, the target must not
    already exist (409 if it does). When forking to an application, a new revision is added if the app
    already exists, or a new application is created. With no snapshotId, a fork to a sandbox copies the
    source sandbox's live state directly and no snapshot is persisted, while a fork to an application
    takes a snapshot its revision then references. This is a WIP endpoint — the full implementation
    depends on the execution plane.

    Args:
        sandbox_name (str):
        body (SandboxForkRequest): Request body for forking a sandbox into an application. Creates
            a new application or adds a canary revision to an existing one.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SandboxError | SandboxForkResponse
    """

    return sync_detailed(
        sandbox_name=sandbox_name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    sandbox_name: str,
    *,
    client: Client,
    body: SandboxForkRequest,
) -> Response[SandboxError | SandboxForkResponse]:
    """Fork sandbox

     Forks a sandbox into a new sandbox or application. When forking to a sandbox, the target must not
    already exist (409 if it does). When forking to an application, a new revision is added if the app
    already exists, or a new application is created. With no snapshotId, a fork to a sandbox copies the
    source sandbox's live state directly and no snapshot is persisted, while a fork to an application
    takes a snapshot its revision then references. This is a WIP endpoint — the full implementation
    depends on the execution plane.

    Args:
        sandbox_name (str):
        body (SandboxForkRequest): Request body for forking a sandbox into an application. Creates
            a new application or adds a canary revision to an existing one.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[SandboxError | SandboxForkResponse]
    """

    kwargs = _get_kwargs(
        sandbox_name=sandbox_name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    sandbox_name: str,
    *,
    client: Client,
    body: SandboxForkRequest,
) -> SandboxError | SandboxForkResponse | None:
    """Fork sandbox

     Forks a sandbox into a new sandbox or application. When forking to a sandbox, the target must not
    already exist (409 if it does). When forking to an application, a new revision is added if the app
    already exists, or a new application is created. With no snapshotId, a fork to a sandbox copies the
    source sandbox's live state directly and no snapshot is persisted, while a fork to an application
    takes a snapshot its revision then references. This is a WIP endpoint — the full implementation
    depends on the execution plane.

    Args:
        sandbox_name (str):
        body (SandboxForkRequest): Request body for forking a sandbox into an application. Creates
            a new application or adds a canary revision to an existing one.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        SandboxError | SandboxForkResponse
    """

    return (
        await asyncio_detailed(
            sandbox_name=sandbox_name,
            client=client,
            body=body,
        )
    ).parsed
