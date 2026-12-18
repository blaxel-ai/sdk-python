from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...types import Response


def _get_kwargs(
    resource_type: str,
    image_name: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/images/{resource_type}/{image_name}/build".format(
            resource_type=quote(str(resource_type), safe=""),
            image_name=quote(str(image_name), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Any | None:
    if response.status_code == 204:
        return None

    if response.status_code == 404:
        return None

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[Any]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    resource_type: str,
    image_name: str,
    *,
    client: Client,
) -> Response[Any]:
    """Cancel container image builds in progress

     Ends every build of this image that is queued or running on the build queue, whether it waits for
    capacity or runs in its build environment. Each cancelled build is filed as failed with the message
    "The build was cancelled.", releases its build quota and its tag reservation, and a build that was
    waiting on it fails the same way; a running build's environment is removed within seconds of the
    answer. Answers 404 when nothing is building, or when the workspace's builds do not use the build
    queue.

    Args:
        resource_type (str):
        image_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        resource_type=resource_type,
        image_name=image_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    resource_type: str,
    image_name: str,
    *,
    client: Client,
) -> Response[Any]:
    """Cancel container image builds in progress

     Ends every build of this image that is queued or running on the build queue, whether it waits for
    capacity or runs in its build environment. Each cancelled build is filed as failed with the message
    "The build was cancelled.", releases its build quota and its tag reservation, and a build that was
    waiting on it fails the same way; a running build's environment is removed within seconds of the
    answer. Answers 404 when nothing is building, or when the workspace's builds do not use the build
    queue.

    Args:
        resource_type (str):
        image_name (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        resource_type=resource_type,
        image_name=image_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
