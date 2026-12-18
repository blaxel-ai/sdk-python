from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.github_runner_job_list import GithubRunnerJobList
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    status: str | Unset = UNSET,
    repository: str | Unset = UNSET,
    label: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
    q: str | Unset = UNSET,
    hide_skipped: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params["status"] = status

    params["repository"] = repository

    params["label"] = label

    params["workflow"] = workflow

    params["q"] = q

    params["hideSkipped"] = hide_skipped

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/github/runners/jobs",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | GithubRunnerJobList | None:
    if response.status_code == 200:
        response_200 = GithubRunnerJobList.from_dict(response.json())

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
) -> Response[Error | GithubRunnerJobList]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    status: str | Unset = UNSET,
    repository: str | Unset = UNSET,
    label: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
    q: str | Unset = UNSET,
    hide_skipped: bool | Unset = False,
) -> Response[Error | GithubRunnerJobList]:
    """List GitHub runner jobs

     Lists the GitHub Actions jobs of the workspace that asked for a Blaxel runner, newest first, without
    their steps. Jobs are kept 30 days.

    Args:
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        status (str | Unset):
        repository (str | Unset):
        label (str | Unset):
        workflow (str | Unset):
        q (str | Unset):
        hide_skipped (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerJobList]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        status=status,
        repository=repository,
        label=label,
        workflow=workflow,
        q=q,
        hide_skipped=hide_skipped,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    status: str | Unset = UNSET,
    repository: str | Unset = UNSET,
    label: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
    q: str | Unset = UNSET,
    hide_skipped: bool | Unset = False,
) -> Error | GithubRunnerJobList | None:
    """List GitHub runner jobs

     Lists the GitHub Actions jobs of the workspace that asked for a Blaxel runner, newest first, without
    their steps. Jobs are kept 30 days.

    Args:
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        status (str | Unset):
        repository (str | Unset):
        label (str | Unset):
        workflow (str | Unset):
        q (str | Unset):
        hide_skipped (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerJobList
    """

    return sync_detailed(
        client=client,
        limit=limit,
        cursor=cursor,
        status=status,
        repository=repository,
        label=label,
        workflow=workflow,
        q=q,
        hide_skipped=hide_skipped,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    status: str | Unset = UNSET,
    repository: str | Unset = UNSET,
    label: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
    q: str | Unset = UNSET,
    hide_skipped: bool | Unset = False,
) -> Response[Error | GithubRunnerJobList]:
    """List GitHub runner jobs

     Lists the GitHub Actions jobs of the workspace that asked for a Blaxel runner, newest first, without
    their steps. Jobs are kept 30 days.

    Args:
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        status (str | Unset):
        repository (str | Unset):
        label (str | Unset):
        workflow (str | Unset):
        q (str | Unset):
        hide_skipped (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GithubRunnerJobList]
    """

    kwargs = _get_kwargs(
        limit=limit,
        cursor=cursor,
        status=status,
        repository=repository,
        label=label,
        workflow=workflow,
        q=q,
        hide_skipped=hide_skipped,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    limit: int | Unset = 50,
    cursor: str | Unset = UNSET,
    status: str | Unset = UNSET,
    repository: str | Unset = UNSET,
    label: str | Unset = UNSET,
    workflow: str | Unset = UNSET,
    q: str | Unset = UNSET,
    hide_skipped: bool | Unset = False,
) -> Error | GithubRunnerJobList | None:
    """List GitHub runner jobs

     Lists the GitHub Actions jobs of the workspace that asked for a Blaxel runner, newest first, without
    their steps. Jobs are kept 30 days.

    Args:
        limit (int | Unset):  Default: 50.
        cursor (str | Unset):
        status (str | Unset):
        repository (str | Unset):
        label (str | Unset):
        workflow (str | Unset):
        q (str | Unset):
        hide_skipped (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GithubRunnerJobList
    """

    return (
        await asyncio_detailed(
            client=client,
            limit=limit,
            cursor=cursor,
            status=status,
            repository=repository,
            label=label,
            workflow=workflow,
            q=q,
            hide_skipped=hide_skipped,
        )
    ).parsed
