from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.github_runner_setup import GithubRunnerSetup
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/github/runners/setup",
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | GithubRunnerSetup | None:
    if response.status_code == 200:
        response_200 = GithubRunnerSetup.from_dict(response.json())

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

    if response.status_code == 502:
        response_502 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_502, response)
        return response_502

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[Error | GithubRunnerSetup]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
) -> Response[Error | GithubRunnerSetup]:
    """Get GitHub runner setup

     Returns what connecting GitHub App installations to the workspace needs, without copying IDs. The
    link to install the Blaxel GitHub App, whether the caller connected a GitHub account to Blaxel and
    the URL that connects one, and the installations of the app that GitHub account can see, with the
    workspace each one is connected to when the caller is a member of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerSetup]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
) -> Error | GithubRunnerSetup | None:
    """Get GitHub runner setup

     Returns what connecting GitHub App installations to the workspace needs, without copying IDs. The
    link to install the Blaxel GitHub App, whether the caller connected a GitHub account to Blaxel and
    the URL that connects one, and the installations of the app that GitHub account can see, with the
    workspace each one is connected to when the caller is a member of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerSetup
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
) -> Response[Error | GithubRunnerSetup]:
    """Get GitHub runner setup

     Returns what connecting GitHub App installations to the workspace needs, without copying IDs. The
    link to install the Blaxel GitHub App, whether the caller connected a GitHub account to Blaxel and
    the URL that connects one, and the installations of the app that GitHub account can see, with the
    workspace each one is connected to when the caller is a member of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerSetup]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
) -> Error | GithubRunnerSetup | None:
    """Get GitHub runner setup

     Returns what connecting GitHub App installations to the workspace needs, without copying IDs. The
    link to install the Blaxel GitHub App, whether the caller connected a GitHub account to Blaxel and
    the URL that connects one, and the installations of the app that GitHub account can see, with the
    workspace each one is connected to when the caller is a member of it.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerSetup
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
