from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.drive_mount_request import DriveMountRequest
from ...models.drive_mount_response import DriveMountResponse
from ...models.error_response import ErrorResponse
from ...types import Response


def _get_kwargs(
    *,
    body: DriveMountRequest,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/drives/mount",
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> DriveMountResponse | ErrorResponse | None:
    if response.status_code == 200:
        response_200 = DriveMountResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 403:
        response_403 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_403, response)
        return response_403

    if response.status_code == 409:
        response_409 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_409, response)
        return response_409

    if response.status_code == 500:
        response_500 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_500, response)
        return response_500

    if response.status_code == 507:
        response_507 = errors.parse_error(response, ErrorResponse.from_dict)
        errors.retain_response(response_507, response)
        return response_507

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(
    *, client: Client, response: httpx.Response
) -> Response[DriveMountResponse | ErrorResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    body: DriveMountRequest,
) -> Response[DriveMountResponse | ErrorResponse]:
    """Attach a drive to a local path

     Mounts an agent drive using the blfs binary to a local path, optionally mounting a subpath within
    the drive. Supports optional UID/GID mapping to remap file ownership between the local sandbox and
    the filer (always mapped to filer UID/GID 0). Mapping values can be set per-request via
    uidMap/gidMap fields, or globally via BLFS_UID_MAP/BLFS_GID_MAP environment variables (request
    values take precedence).

    Args:
        body (DriveMountRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DriveMountResponse | ErrorResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    body: DriveMountRequest,
) -> DriveMountResponse | ErrorResponse | None:
    """Attach a drive to a local path

     Mounts an agent drive using the blfs binary to a local path, optionally mounting a subpath within
    the drive. Supports optional UID/GID mapping to remap file ownership between the local sandbox and
    the filer (always mapped to filer UID/GID 0). Mapping values can be set per-request via
    uidMap/gidMap fields, or globally via BLFS_UID_MAP/BLFS_GID_MAP environment variables (request
    values take precedence).

    Args:
        body (DriveMountRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DriveMountResponse | ErrorResponse
    """

    return sync_detailed(
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    body: DriveMountRequest,
) -> Response[DriveMountResponse | ErrorResponse]:
    """Attach a drive to a local path

     Mounts an agent drive using the blfs binary to a local path, optionally mounting a subpath within
    the drive. Supports optional UID/GID mapping to remap file ownership between the local sandbox and
    the filer (always mapped to filer UID/GID 0). Mapping values can be set per-request via
    uidMap/gidMap fields, or globally via BLFS_UID_MAP/BLFS_GID_MAP environment variables (request
    values take precedence).

    Args:
        body (DriveMountRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DriveMountResponse | ErrorResponse]
    """

    kwargs = _get_kwargs(
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    body: DriveMountRequest,
) -> DriveMountResponse | ErrorResponse | None:
    """Attach a drive to a local path

     Mounts an agent drive using the blfs binary to a local path, optionally mounting a subpath within
    the drive. Supports optional UID/GID mapping to remap file ownership between the local sandbox and
    the filer (always mapped to filer UID/GID 0). Mapping values can be set per-request via
    uidMap/gidMap fields, or globally via BLFS_UID_MAP/BLFS_GID_MAP environment variables (request
    values take precedence).

    Args:
        body (DriveMountRequest):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DriveMountResponse | ErrorResponse
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
        )
    ).parsed
