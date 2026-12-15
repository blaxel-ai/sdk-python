from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.application import Application
from ...models.error import Error
from ...types import Response


def _get_kwargs(
    application_name: str,
    *,
    body: Application,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/applications/{application_name}".format(
            application_name=quote(str(application_name), safe=""),
        ),
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Application | Error | None:
    if response.status_code == 200:
        response_200 = Application.from_dict(response.json())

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


def _build_response(*, client: Client, response: httpx.Response) -> Response[Application | Error]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    application_name: str,
    *,
    client: Client,
    body: Application,
) -> Response[Application | Error]:
    """Update application

     Updates an application's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        application_name (str):
        body (Application): Long-running application deployment that runs your custom code as a
            publicly accessible endpoint. Applications are always public and use mk3 generation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Application | Error]
    """

    kwargs = _get_kwargs(
        application_name=application_name,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    application_name: str,
    *,
    client: Client,
    body: Application,
) -> Application | Error | None:
    """Update application

     Updates an application's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        application_name (str):
        body (Application): Long-running application deployment that runs your custom code as a
            publicly accessible endpoint. Applications are always public and use mk3 generation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Application | Error
    """

    return sync_detailed(
        application_name=application_name,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    application_name: str,
    *,
    client: Client,
    body: Application,
) -> Response[Application | Error]:
    """Update application

     Updates an application's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        application_name (str):
        body (Application): Long-running application deployment that runs your custom code as a
            publicly accessible endpoint. Applications are always public and use mk3 generation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Application | Error]
    """

    kwargs = _get_kwargs(
        application_name=application_name,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    application_name: str,
    *,
    client: Client,
    body: Application,
) -> Application | Error | None:
    """Update application

     Updates an application's configuration and triggers a new deployment. Changes to runtime settings,
    environment variables, or scaling parameters will be applied on the next deployment.

    Args:
        application_name (str):
        body (Application): Long-running application deployment that runs your custom code as a
            publicly accessible endpoint. Applications are always public and use mk3 generation.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Application | Error
    """

    return (
        await asyncio_detailed(
            application_name=application_name,
            client=client,
            body=body,
        )
    ).parsed
