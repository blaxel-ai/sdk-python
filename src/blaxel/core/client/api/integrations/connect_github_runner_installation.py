from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.github_runner_binding import GithubRunnerBinding
from ...types import Response


def _get_kwargs(
    installation_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/github/runners/installations/{installation_id}".format(
            installation_id=quote(str(installation_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | GithubRunnerBinding | None:
    if response.status_code == 200:
        response_200 = GithubRunnerBinding.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 401:
        response_401 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_401, response)
        return response_401

    if response.status_code == 403:
        response_403 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_403, response)
        return response_403

    if response.status_code == 404:
        response_404 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_404, response)
        return response_404

    if response.status_code == 409:
        response_409 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_409, response)
        return response_409

    if response.status_code == 500:
        response_500 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_500, response)
        return response_500

    if response.status_code == 502:
        response_502 = errors.parse_error(response, Error.from_dict)
        errors.retain_response(response_502, response)
        return response_502

    if response.status_code == 503:
        response_503 = errors.parse_error(response, Error.from_dict)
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
) -> Response[Error | GithubRunnerBinding]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    installation_id: str,
    *,
    client: Client,
) -> Response[Error | GithubRunnerBinding]:
    """Connect GitHub installation

     Connects a GitHub App installation to the workspace. An installation connected to another workspace
    must be disconnected there first. The caller's GitHub account, connected to Blaxel, must own the
    installation's account or administer every repository the installation covers.

    Args:
        installation_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerBinding]
    """

    kwargs = _get_kwargs(
        installation_id=installation_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    installation_id: str,
    *,
    client: Client,
) -> Error | GithubRunnerBinding | None:
    """Connect GitHub installation

     Connects a GitHub App installation to the workspace. An installation connected to another workspace
    must be disconnected there first. The caller's GitHub account, connected to Blaxel, must own the
    installation's account or administer every repository the installation covers.

    Args:
        installation_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerBinding
    """

    return sync_detailed(
        installation_id=installation_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    installation_id: str,
    *,
    client: Client,
) -> Response[Error | GithubRunnerBinding]:
    """Connect GitHub installation

     Connects a GitHub App installation to the workspace. An installation connected to another workspace
    must be disconnected there first. The caller's GitHub account, connected to Blaxel, must own the
    installation's account or administer every repository the installation covers.

    Args:
        installation_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerBinding]
    """

    kwargs = _get_kwargs(
        installation_id=installation_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    installation_id: str,
    *,
    client: Client,
) -> Error | GithubRunnerBinding | None:
    """Connect GitHub installation

     Connects a GitHub App installation to the workspace. An installation connected to another workspace
    must be disconnected there first. The caller's GitHub account, connected to Blaxel, must own the
    installation's account or administer every repository the installation covers.

    Args:
        installation_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerBinding
    """

    return (
        await asyncio_detailed(
            installation_id=installation_id,
            client=client,
        )
    ).parsed
