from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import Client
from ...models.secret import Secret
from ...models.upsert_secret_if_none_match import UpsertSecretIfNoneMatch
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    body: Secret,
    if_none_match: UpsertSecretIfNoneMatch | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(if_none_match, Unset):
        headers["If-None-Match"] = str(if_none_match)

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/secrets",
    }

    if type(body) is dict:
        _kwargs["json"] = body
    else:
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: Client, response: httpx.Response) -> Secret | None:
    if response.status_code == 200:
        response_200 = Secret.from_dict(response.json())

        return response_200

    if client.raise_on_unexpected_status:
        raise errors.from_response(
            response.status_code, response.content, response.headers, response=response
        )
    else:
        return None


def _build_response(*, client: Client, response: httpx.Response) -> Response[Secret]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: Client,
    body: Secret,
    if_none_match: UpsertSecretIfNoneMatch | Unset = UNSET,
) -> Response[Secret]:
    """Upsert secret

     Creates or updates a secret by name. Each call that carries a value stores a new immutable version;
    the latest version is the one resolved by the proxy. A call with only name and note changes the note
    of a secret that exists and stores no new version. With If-None-Match set to *, the call only
    creates and is refused with 409 when the secret already exists.

    Args:
        if_none_match (UpsertSecretIfNoneMatch | Unset):
        body (Secret): Workspace secret: a named value the platform keeps for the workspace.
            Values are write-only and can never be read back. Every upsert that carries a value stores
            a new immutable version and the latest one is resolved at runtime. One use is proxy
            routing, where a rule references the secret as {{SECRET:name}}. A secret can be restricted
            to destinations; with none it can be used toward any destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Secret]
    """

    kwargs = _get_kwargs(
        body=body,
        if_none_match=if_none_match,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: Client,
    body: Secret,
    if_none_match: UpsertSecretIfNoneMatch | Unset = UNSET,
) -> Secret | None:
    """Upsert secret

     Creates or updates a secret by name. Each call that carries a value stores a new immutable version;
    the latest version is the one resolved by the proxy. A call with only name and note changes the note
    of a secret that exists and stores no new version. With If-None-Match set to *, the call only
    creates and is refused with 409 when the secret already exists.

    Args:
        if_none_match (UpsertSecretIfNoneMatch | Unset):
        body (Secret): Workspace secret: a named value the platform keeps for the workspace.
            Values are write-only and can never be read back. Every upsert that carries a value stores
            a new immutable version and the latest one is resolved at runtime. One use is proxy
            routing, where a rule references the secret as {{SECRET:name}}. A secret can be restricted
            to destinations; with none it can be used toward any destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Secret
    """

    return sync_detailed(
        client=client,
        body=body,
        if_none_match=if_none_match,
    ).parsed


async def asyncio_detailed(
    *,
    client: Client,
    body: Secret,
    if_none_match: UpsertSecretIfNoneMatch | Unset = UNSET,
) -> Response[Secret]:
    """Upsert secret

     Creates or updates a secret by name. Each call that carries a value stores a new immutable version;
    the latest version is the one resolved by the proxy. A call with only name and note changes the note
    of a secret that exists and stores no new version. With If-None-Match set to *, the call only
    creates and is refused with 409 when the secret already exists.

    Args:
        if_none_match (UpsertSecretIfNoneMatch | Unset):
        body (Secret): Workspace secret: a named value the platform keeps for the workspace.
            Values are write-only and can never be read back. Every upsert that carries a value stores
            a new immutable version and the latest one is resolved at runtime. One use is proxy
            routing, where a rule references the secret as {{SECRET:name}}. A secret can be restricted
            to destinations; with none it can be used toward any destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Secret]
    """

    kwargs = _get_kwargs(
        body=body,
        if_none_match=if_none_match,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: Client,
    body: Secret,
    if_none_match: UpsertSecretIfNoneMatch | Unset = UNSET,
) -> Secret | None:
    """Upsert secret

     Creates or updates a secret by name. Each call that carries a value stores a new immutable version;
    the latest version is the one resolved by the proxy. A call with only name and note changes the note
    of a secret that exists and stores no new version. With If-None-Match set to *, the call only
    creates and is refused with 409 when the secret already exists.

    Args:
        if_none_match (UpsertSecretIfNoneMatch | Unset):
        body (Secret): Workspace secret: a named value the platform keeps for the workspace.
            Values are write-only and can never be read back. Every upsert that carries a value stores
            a new immutable version and the latest one is resolved at runtime. One use is proxy
            routing, where a rule references the secret as {{SECRET:name}}. A secret can be restricted
            to destinations; with none it can be used toward any destination.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Secret
    """

    return (
        await asyncio_detailed(
            client=client,
            body=body,
            if_none_match=if_none_match,
        )
    ).parsed
