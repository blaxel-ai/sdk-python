from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.agent import Agent
from ...models.error import Error
from ...types import Response


def _get_kwargs(
    agent_name: str,
    *,
    body: Agent,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/agents/{agent_name}".format(
            agent_name=quote(str(agent_name), safe=""),
        ),
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Agent | Error | None:
    if response.status_code == 200:
        response_200 = Agent.from_dict(response.json())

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


def _build_response(*, client: Client, response: httpx.Response) -> Response[Agent | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    agent_name: str,
    *,
    client: Client,
    body: Agent,
) -> Response[Agent | Error]:
    """Update agent

     Updates an agent's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        agent_name (str):
        body (Agent): Serverless AI agent deployment that runs your custom agent code as an auto-
            scaling API endpoint. Agents are deployed from your code repository and expose a global
            inference URL for querying.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Agent | Error]
    """

    kwargs = _get_kwargs(
        agent_name=agent_name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    agent_name: str,
    *,
    client: Client,
    body: Agent,
) -> Agent | Error | None:
    """Update agent

     Updates an agent's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        agent_name (str):
        body (Agent): Serverless AI agent deployment that runs your custom agent code as an auto-
            scaling API endpoint. Agents are deployed from your code repository and expose a global
            inference URL for querying.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Agent | Error
    """

    return sync_detailed(
        agent_name=agent_name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    agent_name: str,
    *,
    client: Client,
    body: Agent,
) -> Response[Agent | Error]:
    """Update agent

     Updates an agent's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        agent_name (str):
        body (Agent): Serverless AI agent deployment that runs your custom agent code as an auto-
            scaling API endpoint. Agents are deployed from your code repository and expose a global
            inference URL for querying.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Agent | Error]
    """

    kwargs = _get_kwargs(
        agent_name=agent_name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    agent_name: str,
    *,
    client: Client,
    body: Agent,
) -> Agent | Error | None:
    """Update agent

     Updates an agent's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        agent_name (str):
        body (Agent): Serverless AI agent deployment that runs your custom agent code as an auto-
            scaling API endpoint. Agents are deployed from your code repository and expose a global
            inference URL for querying.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Agent | Error
    """

    return (
        await asyncio_detailed(
            agent_name=agent_name,
            client=client,
            body=body,
        )
    ).parsed
