from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import Client
from ...models.error_response import ErrorResponse
from ...models.multipart_upload_part_response import MultipartUploadPartResponse
from ...models.put_filesystem_multipart_upload_id_part_body import (
    PutFilesystemMultipartUploadIdPartBody,
)
from ...types import UNSET, Response


def _get_kwargs(
    upload_id: str,
    *,
    body: PutFilesystemMultipartUploadIdPartBody,
    part_number: int,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["partNumber"] = part_number

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/filesystem-multipart/{upload_id}/part".format(
            upload_id=quote(str(upload_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["files"] = body.to_multipart()

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: Client, response: httpx.Response
) -> ErrorResponse | MultipartUploadPartResponse | None:
    if response.status_code == 200:
        response_200 = MultipartUploadPartResponse.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = errors.parse_error(response, ErrorResponse.from_dict)

        errors.retain_response(response_400, response)
        return response_400

    if response.status_code == 404:
        response_404 = errors.parse_error(response, ErrorResponse.from_dict)

        errors.retain_response(response_404, response)
        return response_404

    if response.status_code == 500:
        response_500 = errors.parse_error(response, ErrorResponse.from_dict)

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
) -> Response[ErrorResponse | MultipartUploadPartResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    upload_id: str,
    *,
    client: Client,
    body: PutFilesystemMultipartUploadIdPartBody,
    part_number: int,
) -> Response[ErrorResponse | MultipartUploadPartResponse]:
    """Upload part

     Upload a single part of a multipart upload. Re-uploading a part number replaces that part. Wait for
    the previous request for that part to finish before retrying.

    Args:
        upload_id (str):
        part_number (int):
        body (PutFilesystemMultipartUploadIdPartBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | MultipartUploadPartResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        body=body,
        part_number=part_number,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    upload_id: str,
    *,
    client: Client,
    body: PutFilesystemMultipartUploadIdPartBody,
    part_number: int,
) -> ErrorResponse | MultipartUploadPartResponse | None:
    """Upload part

     Upload a single part of a multipart upload. Re-uploading a part number replaces that part. Wait for
    the previous request for that part to finish before retrying.

    Args:
        upload_id (str):
        part_number (int):
        body (PutFilesystemMultipartUploadIdPartBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | MultipartUploadPartResponse
    """

    return sync_detailed(
        upload_id=upload_id,
        client=client,
        body=body,
        part_number=part_number,
    ).parsed


async def asyncio_detailed(
    upload_id: str,
    *,
    client: Client,
    body: PutFilesystemMultipartUploadIdPartBody,
    part_number: int,
) -> Response[ErrorResponse | MultipartUploadPartResponse]:
    """Upload part

     Upload a single part of a multipart upload. Re-uploading a part number replaces that part. Wait for
    the previous request for that part to finish before retrying.

    Args:
        upload_id (str):
        part_number (int):
        body (PutFilesystemMultipartUploadIdPartBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ErrorResponse | MultipartUploadPartResponse]
    """

    kwargs = _get_kwargs(
        upload_id=upload_id,
        body=body,
        part_number=part_number,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    upload_id: str,
    *,
    client: Client,
    body: PutFilesystemMultipartUploadIdPartBody,
    part_number: int,
) -> ErrorResponse | MultipartUploadPartResponse | None:
    """Upload part

     Upload a single part of a multipart upload. Re-uploading a part number replaces that part. Wait for
    the previous request for that part to finish before retrying.

    Args:
        upload_id (str):
        part_number (int):
        body (PutFilesystemMultipartUploadIdPartBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ErrorResponse | MultipartUploadPartResponse
    """

    return (
        await asyncio_detailed(
            upload_id=upload_id,
            client=client,
            body=body,
            part_number=part_number,
        )
    ).parsed
