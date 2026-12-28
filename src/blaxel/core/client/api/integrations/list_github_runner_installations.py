from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.github_runner_binding import GithubRunnerBinding
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/github/runners/installations",
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | list[GithubRunnerBinding] | None:
    if response.status_code == 200:
        response_200 = []
        _response_200 = response.json()
        for componentsschemas_github_runner_bindings_item_data in _response_200:
            componentsschemas_github_runner_bindings_item = GithubRunnerBinding.from_dict(
                componentsschemas_github_runner_bindings_item_data
            )

            response_200.append(componentsschemas_github_runner_bindings_item)

        return response_200

    if response.status_code == 401:
        response_401 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_401, response)
        return response_401

    if response.status_code == 403:
        response_403 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_403, response)
        return response_403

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


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[Error | list[GithubRunnerBinding]]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
) -> Response[Error | list[GithubRunnerBinding]]:
    """List connected GitHub installations

     Lists the GitHub App installations connected to the workspace. Workflow jobs of a connected
    installation whose runs-on label is blaxel-<runner>[-<vcpu>] run in the workspace's sandboxes.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | list[GithubRunnerBinding]]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
) -> Error | list[GithubRunnerBinding] | None:
    """List connected GitHub installations

     Lists the GitHub App installations connected to the workspace. Workflow jobs of a connected
    installation whose runs-on label is blaxel-<runner>[-<vcpu>] run in the workspace's sandboxes.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | list[GithubRunnerBinding]
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
) -> Response[Error | list[GithubRunnerBinding]]:
    """List connected GitHub installations

     Lists the GitHub App installations connected to the workspace. Workflow jobs of a connected
    installation whose runs-on label is blaxel-<runner>[-<vcpu>] run in the workspace's sandboxes.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | list[GithubRunnerBinding]]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
) -> Error | list[GithubRunnerBinding] | None:
    """List connected GitHub installations

     Lists the GitHub App installations connected to the workspace. Workflow jobs of a connected
    installation whose runs-on label is blaxel-<runner>[-<vcpu>] run in the workspace's sandboxes.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | list[GithubRunnerBinding]
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
