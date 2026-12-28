from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.get_workspace_features_response_200 import GetWorkspaceFeaturesResponse200
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/features",
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | GetWorkspaceFeaturesResponse200 | None:
    if response.status_code == 200:
        response_200 = GetWorkspaceFeaturesResponse200.from_dict(response.json())

        return response_200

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

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[Error | GetWorkspaceFeaturesResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
) -> Response[Error | GetWorkspaceFeaturesResponse200]:
    """Get enabled features for workspace

     Returns only the feature flags that are currently enabled for the specified workspace. Disabled
    features are not included to prevent information leakage. Use it to check whether a gated feature is
    on before calling it, for example the key fork for sandbox snapshots and forks. An endpoint called
    while its feature is off answers 403 with the error code FEATURE_NOT_ENABLED and the same key in its
    feature field.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetWorkspaceFeaturesResponse200]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
) -> Error | GetWorkspaceFeaturesResponse200 | None:
    """Get enabled features for workspace

     Returns only the feature flags that are currently enabled for the specified workspace. Disabled
    features are not included to prevent information leakage. Use it to check whether a gated feature is
    on before calling it, for example the key fork for sandbox snapshots and forks. An endpoint called
    while its feature is off answers 403 with the error code FEATURE_NOT_ENABLED and the same key in its
    feature field.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetWorkspaceFeaturesResponse200
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
) -> Response[Error | GetWorkspaceFeaturesResponse200]:
    """Get enabled features for workspace

     Returns only the feature flags that are currently enabled for the specified workspace. Disabled
    features are not included to prevent information leakage. Use it to check whether a gated feature is
    on before calling it, for example the key fork for sandbox snapshots and forks. An endpoint called
    while its feature is off answers 403 with the error code FEATURE_NOT_ENABLED and the same key in its
    feature field.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetWorkspaceFeaturesResponse200]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
) -> Error | GetWorkspaceFeaturesResponse200 | None:
    """Get enabled features for workspace

     Returns only the feature flags that are currently enabled for the specified workspace. Disabled
    features are not included to prevent information leakage. Use it to check whether a gated feature is
    on before calling it, for example the key fork for sandbox snapshots and forks. An endpoint called
    while its feature is off answers 403 with the error code FEATURE_NOT_ENABLED and the same key in its
    feature field.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetWorkspaceFeaturesResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
