"""Declared drive and volume error statuses reach the caller as a typed error.

Runs the generated client and the drive wrapper against an httpx mock
transport, so the real response parsing is exercised.
"""

import httpx
import pytest

from blaxel.core.client import errors
from blaxel.core.client.api.drives import delete_drive, get_drive, list_drives
from blaxel.core.client.api.volumes import update_volume
from blaxel.core.client.client import Client
from blaxel.core.client.models.error import Error
from blaxel.core.client.models.volume import Volume
from blaxel.core.drive import drive as drive_module
from blaxel.core.drive.drive import DriveAPIError, DriveInstance, SyncDriveInstance
from blaxel.core.volume import volume as volume_module
from blaxel.core.volume.volume import SyncVolumeInstance, VolumeAPIError

BASE_URL = "https://api.blaxel.test"
DISABLED = {"error": "Drives feature is not enabled for this workspace", "code": 403}


def _client(status: int, **body) -> Client:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status, **body)

    http = httpx.Client(base_url=BASE_URL, transport=httpx.MockTransport(handler))
    return Client(base_url=BASE_URL).set_httpx_client(http)


def _volume() -> Volume:
    return Volume(metadata={"name": "v"}, spec={"size": 1024})  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "call",
    [
        lambda c: list_drives.sync(client=c),
        lambda c: get_drive.sync("d", client=c),
        lambda c: delete_drive.sync("d", client=c),
    ],
    ids=["list", "get", "delete"],
)
def test_drives_disabled_403_returns_error(call) -> None:
    result = call(_client(403, json=DISABLED))

    assert isinstance(result, Error)
    assert result.error == DISABLED["error"]
    assert result.code == 403


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 500])
def test_update_volume_declared_status_returns_error(status: int) -> None:
    body = {"error": "Volume not found", "code": status}
    result = update_volume.sync("v", client=_client(status, json=body), body=_volume())

    assert isinstance(result, Error)
    assert result.code == status


@pytest.mark.parametrize(
    "content",
    [b"<html>blocked</html>", b"", b"{}", b'{"code": 404}', b"[]"],
    ids=["html", "empty", "empty-object", "no-error-field", "list"],
)
def test_unparsable_declared_error_body_raises_typed_status(content: bytes) -> None:
    client = _client(404, content=content)

    with pytest.raises(errors.UnexpectedStatus) as exc_info:
        get_drive.sync("d", client=client)
    assert exc_info.value.status_code == 404

    with pytest.raises(errors.UnexpectedStatus):
        update_volume.sync("v", client=client, body=_volume())


@pytest.mark.parametrize("status", [401, 403, 404])
def test_sync_drive_delete_raises_instead_of_returning_error(monkeypatch, status) -> None:
    body = {"error": f"drive request failed ({status})", "code": status}
    monkeypatch.setattr(drive_module, "client", _client(status, json=body))

    with pytest.raises(DriveAPIError) as exc_info:
        SyncDriveInstance.delete("d")  # pyright: ignore[reportCallIssue]

    assert exc_info.value.status_code == status


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [401, 403, 404])
async def test_async_drive_delete_raises_instead_of_returning_error(monkeypatch, status) -> None:
    body = {"error": f"drive request failed ({status})", "code": status}

    async def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(status, json=body)

    http = httpx.AsyncClient(base_url=BASE_URL, transport=httpx.MockTransport(handler))
    monkeypatch.setattr(type(drive_module.client), "get_async_httpx_client", lambda self: http)

    with pytest.raises(DriveAPIError) as exc_info:
        await DriveInstance.delete("d")  # pyright: ignore[reportCallIssue]

    assert exc_info.value.status_code == status


def test_string_error_code_falls_back_to_http_status(monkeypatch) -> None:
    body = {"error": "Drive not found", "code": "RESOURCE_NOT_FOUND"}
    monkeypatch.setattr(drive_module, "client", _client(404, json=body))

    with pytest.raises(DriveAPIError) as exc_info:
        SyncDriveInstance.delete("d")  # pyright: ignore[reportCallIssue]

    assert exc_info.value.status_code == 404
    assert str(exc_info.value).startswith("Drive not found")


def test_rejected_volume_update_raises_volume_api_error(monkeypatch) -> None:
    reason = "volume size cannot be decreased"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(
                200, json={"metadata": {"name": "v"}, "spec": {"size": 1024, "region": "r"}}
            )
        return httpx.Response(400, json={"error": reason, "code": "FIELD_VALUE_NOT_SUPPORTED"})

    http = httpx.Client(base_url=BASE_URL, transport=httpx.MockTransport(handler))
    monkeypatch.setattr(volume_module, "client", Client(base_url=BASE_URL).set_httpx_client(http))

    with pytest.raises(VolumeAPIError) as exc_info:
        SyncVolumeInstance.update("v", {"size": 512})  # pyright: ignore[reportCallIssue]

    assert exc_info.value.status_code == 400
    assert reason in str(exc_info.value)
