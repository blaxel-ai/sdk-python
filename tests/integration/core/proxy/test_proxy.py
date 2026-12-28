"""Dedicated proxy integration tests.

Dedicated proxies are a preview feature that must be enabled for the workspace (contact
Blaxel), so these tests are opt-in:

- ``RUN_PROXY_RESOURCE_TESTS=1`` runs them. They create proxies in the default VPC of
  ``BL_REGION`` and delete them on teardown. Deploying one can take more than a minute.
- ``BL_TEST_EGRESS_GATEWAY=<name>`` also runs the egress gateway case, with a proxy that
  leaves through that gateway. The gateway must already be deployed in the default VPC,
  in ``BL_REGION``.
"""

import asyncio
import os
import time

import pytest
import pytest_asyncio

from blaxel.core import ProxyAPIError, ProxyInstance, SyncProxyInstance
from tests.helpers import default_region, unique_name

pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_PROXY_RESOURCE_TESTS"),
    reason="dedicated proxies are a preview feature; set RUN_PROXY_RESOURCE_TESTS=1 to enable",
)

EGRESS_GATEWAY = os.environ.get("BL_TEST_EGRESS_GATEWAY")
DEPLOY_TIMEOUT = 300.0
DELETE_TIMEOUT = 120.0


def _proxy_name(prefix: str = "sdk-proxy") -> str:
    return unique_name(prefix).replace(".", "-")


async def _delete_with_retry(name: str) -> None:
    """Delete a proxy, retrying while its deploy is starting (409) or it cannot be stopped
    yet (503). A proxy already gone (404) is fine."""
    deadline = time.monotonic() + DELETE_TIMEOUT
    while True:
        try:
            await ProxyInstance.delete(name)
            return
        except ProxyAPIError as e:
            if e.status_code == 404:
                return
            if e.status_code not in (409, 503) or time.monotonic() >= deadline:
                raise
            await asyncio.sleep(3)


async def _wait_gone(name: str) -> None:
    deadline = time.monotonic() + DELETE_TIMEOUT
    while time.monotonic() < deadline:
        try:
            proxy = await ProxyInstance.get(name)
        except ProxyAPIError as e:
            assert e.status_code == 404
            return
        assert proxy.status == "DELETING"
        await asyncio.sleep(2)
    pytest.fail(f"proxy {name} still listed {DELETE_TIMEOUT:.0f}s after its delete")


@pytest.mark.asyncio(loop_scope="class")
class TestProxies:
    created: list[str] = []

    @pytest_asyncio.fixture(autouse=True, scope="class", loop_scope="class")
    async def cleanup(self, request):
        request.cls.created = []
        yield
        for name in request.cls.created:
            try:
                await _delete_with_retry(name)
            except ProxyAPIError:
                pass

    async def _create(self, **config) -> ProxyInstance:
        name = config.setdefault("name", _proxy_name())
        config.setdefault("region", default_region)
        self.created.append(name)
        return await ProxyInstance.create(config)

    async def test_create_get_list_delete(self):
        proxy = await self._create(display_name="SDK test proxy", leaf_certificate_lifetime="12h")
        assert proxy.vpc_name == "default"
        assert proxy.region == default_region
        assert proxy.display_name == "SDK test proxy"
        assert proxy.leaf_certificate_lifetime == "12h"
        assert proxy.status == "DEACTIVATED"
        assert proxy.egress_gateway is None

        fetched = await ProxyInstance.get(proxy.name)
        assert fetched.name == proxy.name
        assert fetched.deployment_id == proxy.deployment_id

        assert proxy.name in {p.name for p in await ProxyInstance.list()}
        assert proxy.name in {p.name for p in await ProxyInstance.list_all()}
        assert f"default-{default_region}" in {p.name for p in await ProxyInstance.list()}

        updated = await proxy.update("6h")
        assert updated.leaf_certificate_lifetime == "6h"

        await proxy.delete()
        await _wait_gone(proxy.name)
        self.created.remove(proxy.name)

    async def test_duplicate_name_refused(self):
        proxy = await self._create()
        with pytest.raises(ProxyAPIError) as error:
            await ProxyInstance.create({"name": proxy.name, "region": default_region})
        assert error.value.status_code == 409

        existing = await ProxyInstance.create_if_not_exists(
            {"name": proxy.name, "region": default_region}
        )
        assert existing.deployment_id == proxy.deployment_id

    @pytest.mark.parametrize(
        "name",
        ["Not_Valid", "default-reserved", "x" * 50],
        ids=["uppercase", "default-prefix", "too-long"],
    )
    async def test_invalid_name_refused(self, name):
        self.created.append(name)  # deleted on teardown if the API ever accepts it
        with pytest.raises(ProxyAPIError) as error:
            await ProxyInstance.create({"name": name, "region": default_region})
        assert error.value.status_code == 400

    async def test_get_unknown_proxy_refused(self):
        with pytest.raises(ProxyAPIError) as error:
            await ProxyInstance.get(_proxy_name("sdk-proxy-missing"))
        assert error.value.status_code == 404

    async def test_reset_never_deployed_refused(self):
        proxy = await self._create()
        with pytest.raises(ProxyAPIError) as error:
            await proxy.reset()
        assert error.value.status_code == 409

    async def test_deploy_then_reset(self):
        proxy = await self._create()

        deploying = await proxy.deploy()
        assert deploying.status in ("DEPLOYING", "DEPLOYED")
        deployed = await deploying.wait(timeout=DEPLOY_TIMEOUT)
        assert deployed.status == "DEPLOYED"

        # Deploying a deployed proxy changes nothing.
        assert (await deployed.deploy()).status == "DEPLOYED"

        reset = await deployed.reset()
        assert reset.status == "DEACTIVATED"
        assert (await ProxyInstance.get(proxy.name)).status == "DEACTIVATED"

    @pytest.mark.skipif(
        not EGRESS_GATEWAY,
        reason="needs a deployed egress gateway; set BL_TEST_EGRESS_GATEWAY to its name",
    )
    async def test_egress_gateway(self):
        proxy = await self._create(egress_gateway=EGRESS_GATEWAY)
        assert proxy.egress_gateway == EGRESS_GATEWAY
        assert (await ProxyInstance.get(proxy.name)).egress_gateway == EGRESS_GATEWAY

        deployed = await (await proxy.deploy()).wait(timeout=DEPLOY_TIMEOUT)
        assert deployed.status == "DEPLOYED"
        assert deployed.egress_gateway == EGRESS_GATEWAY


class TestSyncProxies:
    def test_sync_create_get_delete(self):
        name = _proxy_name("sdk-proxy-sync")
        try:
            proxy = SyncProxyInstance.create({"name": name, "region": default_region})
            assert isinstance(proxy, SyncProxyInstance)
            assert SyncProxyInstance.get(name).deployment_id == proxy.deployment_id
            assert name in {p.name for p in SyncProxyInstance.list()}
        finally:
            try:
                SyncProxyInstance.delete(name)
            except ProxyAPIError as e:
                if e.status_code != 404:
                    raise
