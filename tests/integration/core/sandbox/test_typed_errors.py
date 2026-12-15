"""Live typed-error contract, including sync/async parity and resource cleanup."""

import pytest
import pytest_asyncio

from blaxel.core import (
    BlaxelError,
    SandboxAPIError,
    SandboxInstance,
    Snapshot,
    SyncSandboxInstance,
    is_blaxel_error,
    is_feature_not_enabled_error,
)
from blaxel.core.client import client
from blaxel.core.client.api.images import get_image
from blaxel.core.client.api.workspaces.get_workspace_features import (
    asyncio as get_workspace_features,
)
from blaxel.core.client.models import GetWorkspaceFeaturesResponse200
from tests.helpers import default_image, default_labels, default_region, unique_name


@pytest.mark.asyncio(loop_scope="class")
class TestTypedErrors:
    names: set[str]

    @pytest_asyncio.fixture(scope="class", loop_scope="class", autouse=True)
    async def cleanup(self):
        type(self).names = set()
        yield
        for name in self.names:
            try:
                sandbox = await SandboxInstance.get(name)
                await sandbox.delete()
            except SandboxAPIError as error:
                if error.status != 404:
                    raise

    @staticmethod
    def check_response(error: BlaxelError, status: int) -> None:
        assert is_blaxel_error(error)
        assert error.status == status
        assert error.response is not None
        assert error.response.status_code == status
        with pytest.raises(RuntimeError, match="request"):
            _ = error.response.request
        assert isinstance(error.body, dict)
        assert error.message == str(error)
        print(f"live error: status={error.status} code={error.code} request_id={error.request_id}")

    async def test_missing_image_is_not_a_gateway_404(self):
        with pytest.raises(BlaxelError) as caught:
            await get_image.asyncio_detailed("sandbox", unique_name("missing-image"), client=client)
        error = caught.value
        self.check_response(error, 404)
        assert error.code == "RESOURCE_NOT_FOUND"
        assert error.retryable is False
        assert error.origin is None
        assert error.response.headers["x-blaxel-error-code"] == error.code
        assert "x-blaxel-source" not in error.response.headers

    @pytest.mark.parametrize("sync", [False, True])
    async def test_missing_sandbox(self, sync):
        name = unique_name("typed-errors-missing")
        with pytest.raises(SandboxAPIError) as caught:
            if sync:
                SyncSandboxInstance.get(name)
            else:
                await SandboxInstance.get(name)
        self.check_response(caught.value, 404)
        # The generic endpoint keeps the legacy string code and numeric wire code.
        assert caught.value.body["code"] == 404

    @pytest.mark.parametrize("sync", [False, True])
    async def test_invalid_image(self, sync):
        name = unique_name("typed-errors-image")
        self.names.add(name)
        config = {
            "name": name,
            "image": "this-image-does-not-exist-pm2046",
            "region": default_region,
            "labels": default_labels,
        }
        with pytest.raises(SandboxAPIError) as caught:
            if sync:
                SyncSandboxInstance.create(config, timeout=20)
            else:
                await SandboxInstance.create(config, timeout=20)
        self.check_response(caught.value, 400)
        assert is_blaxel_error(caught.value, ["INVALID_IMAGE", "IMAGE_NOT_FOUND"])

    @pytest.mark.parametrize("sync", [False, True])
    async def test_duplicate_sandbox_name(self, sync):
        name = unique_name("typed-errors-duplicate")
        self.names.add(name)
        config = {
            "name": name,
            "image": default_image,
            "region": default_region,
            "labels": default_labels,
            "ttl": "5m",
        }
        await SandboxInstance.create(config, timeout=20)
        with pytest.raises(SandboxAPIError) as caught:
            if sync:
                SyncSandboxInstance.create(config, timeout=20)
            else:
                await SandboxInstance.create(config, timeout=20)
        self.check_response(caught.value, 409)
        assert is_blaxel_error(caught.value, "SANDBOX_ALREADY_EXISTS")

    async def test_feature_not_enabled(self):
        features = await get_workspace_features(client=client)
        assert isinstance(features, GetWorkspaceFeaturesResponse200), features
        if (features.to_dict().get("features") or {}).get("fork"):
            pytest.skip("the workspace has the fork feature")
        with pytest.raises(BlaxelError) as caught:
            await Snapshot.list()
        assert caught.value.status == 403
        body = caught.value.body if isinstance(caught.value.body, dict) else {}
        headers = caught.value.response.headers if caught.value.response is not None else {}
        sent = {body.get("code"), body.get("error_code"), headers.get("x-blaxel-error-code")}
        if "FEATURE_NOT_ENABLED" not in sent:
            pytest.skip("the API does not send FEATURE_NOT_ENABLED yet")
        assert is_feature_not_enabled_error(caught.value, "fork")
