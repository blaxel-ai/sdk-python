from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.github_runner_run_list import GithubRunnerRunList
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    days: int | Unset = 7,
    repository: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["days"] = days

    params["repository"] = repository

    params["workflow"] = workflow

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/github/runners/runs",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | GithubRunnerRunList | None:
    if response.status_code == 200:
        response_200 = GithubRunnerRunList.from_dict(response.json())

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
) -> Response[Error | GithubRunnerRunList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    days: int | Unset = 7,
    repository: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
) -> Response[Error | GithubRunnerRunList]:
    """List GitHub runner workflow runs

     Lists the GitHub Actions workflow runs whose jobs asked for Blaxel runners over the last days,
    newest first, at most 100, each with those jobs. A run's status, conclusion and times come from its
    jobs on Blaxel runners only. Reads the window's newest 5000 jobs.

    Args:
        days (int | Unset):  Default: 7.
        repository (str | Unset):
        workflow (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerRunList]
    """

    kwargs = _get_kwargs(
        days=days,
        repository=repository,
        workflow=workflow,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    days: int | Unset = 7,
    repository: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
) -> Error | GithubRunnerRunList | None:
    """List GitHub runner workflow runs

     Lists the GitHub Actions workflow runs whose jobs asked for Blaxel runners over the last days,
    newest first, at most 100, each with those jobs. A run's status, conclusion and times come from its
    jobs on Blaxel runners only. Reads the window's newest 5000 jobs.

    Args:
        days (int | Unset):  Default: 7.
        repository (str | Unset):
        workflow (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerRunList
    """

    return sync_detailed(
        client=client,
        days=days,
        repository=repository,
        workflow=workflow,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    days: int | Unset = 7,
    repository: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
) -> Response[Error | GithubRunnerRunList]:
    """List GitHub runner workflow runs

     Lists the GitHub Actions workflow runs whose jobs asked for Blaxel runners over the last days,
    newest first, at most 100, each with those jobs. A run's status, conclusion and times come from its
    jobs on Blaxel runners only. Reads the window's newest 5000 jobs.

    Args:
        days (int | Unset):  Default: 7.
        repository (str | Unset):
        workflow (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerRunList]
    """

    kwargs = _get_kwargs(
        days=days,
        repository=repository,
        workflow=workflow,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    days: int | Unset = 7,
    repository: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
) -> Error | GithubRunnerRunList | None:
    """List GitHub runner workflow runs

     Lists the GitHub Actions workflow runs whose jobs asked for Blaxel runners over the last days,
    newest first, at most 100, each with those jobs. A run's status, conclusion and times come from its
    jobs on Blaxel runners only. Reads the window's newest 5000 jobs.

    Args:
        days (int | Unset):  Default: 7.
        repository (str | Unset):
        workflow (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerRunList
    """

    return (
        await asyncio_detailed(
            client=client,
            days=days,
            repository=repository,
            workflow=workflow,
        )
    ).parsed
