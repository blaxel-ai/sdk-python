from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.cleanup_images_response_200 import CleanupImagesResponse200
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    dry_run: bool | Unset = False,
    keep_latest: bool | Unset = False,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["dryRun"] = dry_run

    params["keepLatest"] = keep_latest

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/images",
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> CleanupImagesResponse200 | None:
    if response.status_code == 200:
        response_200 = CleanupImagesResponse200.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[CleanupImagesResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    dry_run: bool | Unset = False,
    keep_latest: bool | Unset = False,
) -> Response[CleanupImagesResponse200]:
    """Cleanup unused container images

     Cleans up unused container images in the workspace registry. Only removes images that are not
    currently referenced by any active agent, function, sandbox, or job deployment. One call runs for a
    limited time; when hasMore is true, only part of the unused images were deleted and the call should
    be repeated. Images are never removed automatically, only by this call or an explicit delete, so an
    image does not need a running sandbox to be kept.

    Args:
        dry_run (bool | Unset):  Default: False.
        keep_latest (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CleanupImagesResponse200]
    """

    kwargs = _get_kwargs(
        dry_run=dry_run,
        keep_latest=keep_latest,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    dry_run: bool | Unset = False,
    keep_latest: bool | Unset = False,
) -> CleanupImagesResponse200 | None:
    """Cleanup unused container images

     Cleans up unused container images in the workspace registry. Only removes images that are not
    currently referenced by any active agent, function, sandbox, or job deployment. One call runs for a
    limited time; when hasMore is true, only part of the unused images were deleted and the call should
    be repeated. Images are never removed automatically, only by this call or an explicit delete, so an
    image does not need a running sandbox to be kept.

    Args:
        dry_run (bool | Unset):  Default: False.
        keep_latest (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CleanupImagesResponse200
    """

    return sync_detailed(
        client=client,
        dry_run=dry_run,
        keep_latest=keep_latest,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    dry_run: bool | Unset = False,
    keep_latest: bool | Unset = False,
) -> Response[CleanupImagesResponse200]:
    """Cleanup unused container images

     Cleans up unused container images in the workspace registry. Only removes images that are not
    currently referenced by any active agent, function, sandbox, or job deployment. One call runs for a
    limited time; when hasMore is true, only part of the unused images were deleted and the call should
    be repeated. Images are never removed automatically, only by this call or an explicit delete, so an
    image does not need a running sandbox to be kept.

    Args:
        dry_run (bool | Unset):  Default: False.
        keep_latest (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[CleanupImagesResponse200]
    """

    kwargs = _get_kwargs(
        dry_run=dry_run,
        keep_latest=keep_latest,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    dry_run: bool | Unset = False,
    keep_latest: bool | Unset = False,
) -> CleanupImagesResponse200 | None:
    """Cleanup unused container images

     Cleans up unused container images in the workspace registry. Only removes images that are not
    currently referenced by any active agent, function, sandbox, or job deployment. One call runs for a
    limited time; when hasMore is true, only part of the unused images were deleted and the call should
    be repeated. Images are never removed automatically, only by this call or an explicit delete, so an
    image does not need a running sandbox to be kept.

    Args:
        dry_run (bool | Unset):  Default: False.
        keep_latest (bool | Unset):  Default: False.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        CleanupImagesResponse200
    """

    return (
        await asyncio_detailed(
            client=client,
            dry_run=dry_run,
            keep_latest=keep_latest,
        )
    ).parsed
