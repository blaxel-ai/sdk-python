from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error import Error
from ...models.test_feature_flag_response_200 import TestFeatureFlagResponse200
from ...types import UNSET, Response, Unset


def _get_kwargs(
    feature_key: str,
    *,
    account: str | Unset = UNSET,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    params["account"] = account

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/features/{feature_key}".format(
            feature_key=quote(str(feature_key), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> Error | TestFeatureFlagResponse200 | None:
    if response.status_code == 200:
        response_200 = TestFeatureFlagResponse200.from_dict(response.json())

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
) -> Response[Error | TestFeatureFlagResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    feature_key: str,
    *,
    client: Client,
    account: str | Unset = UNSET,
) -> Response[Error | TestFeatureFlagResponse200]:
    """Retrieve feature flag evaluation for workspace

     Evaluates a specific feature flag for the workspace with full details including variant and payload.
    Useful for testing and debugging feature flag targeting.

    Args:
        feature_key (str):
        account (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TestFeatureFlagResponse200]
    """

    kwargs = _get_kwargs(
        feature_key=feature_key,
        account=account,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    feature_key: str,
    *,
    client: Client,
    account: str | Unset = UNSET,
) -> Error | TestFeatureFlagResponse200 | None:
    """Retrieve feature flag evaluation for workspace

     Evaluates a specific feature flag for the workspace with full details including variant and payload.
    Useful for testing and debugging feature flag targeting.

    Args:
        feature_key (str):
        account (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TestFeatureFlagResponse200
    """

    return sync_detailed(
        feature_key=feature_key,
        client=client,
        account=account,
    ).parsed


async def asyncio_detailed(
    feature_key: str,
    *,
    client: Client,
    account: str | Unset = UNSET,
) -> Response[Error | TestFeatureFlagResponse200]:
    """Retrieve feature flag evaluation for workspace

     Evaluates a specific feature flag for the workspace with full details including variant and payload.
    Useful for testing and debugging feature flag targeting.

    Args:
        feature_key (str):
        account (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | TestFeatureFlagResponse200]
    """

    kwargs = _get_kwargs(
        feature_key=feature_key,
        account=account,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    feature_key: str,
    *,
    client: Client,
    account: str | Unset = UNSET,
) -> Error | TestFeatureFlagResponse200 | None:
    """Retrieve feature flag evaluation for workspace

     Evaluates a specific feature flag for the workspace with full details including variant and payload.
    Useful for testing and debugging feature flag targeting.

    Args:
        feature_key (str):
        account (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | TestFeatureFlagResponse200
    """

    return (
        await asyncio_detailed(
            feature_key=feature_key,
            client=client,
            account=account,
        )
    ).parsed
