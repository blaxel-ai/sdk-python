"""Unit tests for the dedicated proxy wrapper, against the real generated client through httpx."""

import json

import httpx
import pytest

from blaxel.core import ProxyAPIError, ProxyCreateConfiguration, ProxyInstance, SyncProxyInstance
from blaxel.core.client.client import client as api_client
from blaxel.core.client.models import Proxy
from blaxel.core.proxy import proxy as proxy_module


def proxy_body(name="payments", vpc="default", status="DEACTIVATED", **spec) -> dict:
    return {
        "metadata": {"name": name, "vpcName": vpc, "workspace": "test"},
        "spec": {"region": "us-pdx-1", "kms": ["default"], **spec},
        "status": status,
    }


def as_proxy(body: dict) -> Proxy:
    proxy = Proxy.from_dict(body)
    assert proxy is not None
    return proxy


@pytest.fixture
def serve(monkeypatch):
    """Answer the SDK's requests with ``handler(request) -> (status, json)``."""
    monkeypatch.setattr(proxy_module.time, "sleep", lambda _: None)

    async def no_sleep(_):
        return None

    monkeypatch.setattr(proxy_module.asyncio, "sleep", no_sleep)
    requests: list[httpx.Request] = []

    def install(handler):
        def respond(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            status, body = handler(request)
            return httpx.Response(status, json=body, request=request)

        transport = httpx.MockTransport(respond)
        sync_http = httpx.Client(base_url="https://api.blaxel.test", transport=transport)
        async_http = httpx.AsyncClient(base_url="https://api.blaxel.test", transport=transport)
        monkeypatch.setattr(type(api_client), "get_httpx_client", lambda self: sync_http)
        monkeypatch.setattr(type(api_client), "get_async_httpx_client", lambda self: async_http)
        return requests

    return install


def test_configuration_sets_only_given_fields():
    body = ProxyCreateConfiguration(
        name="payments", region="us-pdx-1", egress_gateway="my-egress-gateway"
    ).to_proxy()
    assert body.to_dict() == {
        "metadata": {"name": "payments"},
        "spec": {"region": "us-pdx-1", "egressGateway": "my-egress-gateway"},
    }


def test_configuration_requires_name_and_region(monkeypatch):
    with pytest.raises(ValueError):
        ProxyCreateConfiguration.from_dict({"region": "us-pdx-1"})
    monkeypatch.setattr(type(proxy_module.settings), "region", property(lambda self: None))
    with pytest.raises(ValueError):
        ProxyCreateConfiguration(name="payments").to_proxy()


@pytest.mark.asyncio
async def test_create_posts_to_the_vpc_with_every_spec_field(serve):
    requests = serve(lambda request: (200, proxy_body(vpc="prod", egressGateway="gw")))

    proxy = await ProxyInstance.create(
        {
            "name": "payments",
            "region": "us-pdx-1",
            "vpc_name": "prod",
            "display_name": "Payments proxy",
            "egress_gateway": "gw",
            "leaf_certificate_lifetime": "12h",
            "lock_destinations": True,
            "session_tags": ["team"],
        }
    )

    assert requests[0].method == "POST"
    assert requests[0].url.path == "/vpcs/prod/proxies"
    assert json.loads(requests[0].content) == {
        "metadata": {"name": "payments", "displayName": "Payments proxy"},
        "spec": {
            "region": "us-pdx-1",
            "egressGateway": "gw",
            "leafCertificateLifetime": "12h",
            "lockDestinations": True,
            "sessionTags": ["team"],
        },
    }
    assert proxy.vpc_name == "prod"
    assert proxy.egress_gateway == "gw"
    assert proxy.kms == ["default"]
    assert proxy.status == "DEACTIVATED"


@pytest.mark.asyncio
async def test_create_conflict_raises_and_create_if_not_exists_returns_existing(serve):
    def handler(request):
        if request.method == "POST":
            return 409, {"error": "Proxy already exists", "code": 409}
        return 200, proxy_body(status="DEPLOYED")

    requests = serve(handler)

    with pytest.raises(ProxyAPIError) as error:
        await ProxyInstance.create({"name": "payments", "region": "us-pdx-1"})
    assert error.value.status_code == 409

    proxy = await ProxyInstance.create_if_not_exists({"name": "payments", "region": "us-pdx-1"})
    assert proxy.status == "DEPLOYED"
    assert [(r.method, r.url.path) for r in requests[-2:]] == [
        ("POST", "/vpcs/default/proxies"),
        ("GET", "/vpcs/default/proxies/payments"),
    ]


@pytest.mark.asyncio
async def test_actions_on_class_and_instance_hit_the_proxy_routes(serve):
    requests = serve(lambda request: (200, proxy_body(vpc="prod", status="DEPLOYING")))

    proxy = await ProxyInstance.get("payments", vpc_name="prod")
    await proxy.deploy()
    await proxy.reset()
    await proxy.upgrade()
    await proxy.attach_kms("team-kms")
    await proxy.detach_kms("team-kms")
    await proxy.delete()
    await ProxyInstance.deploy("payments")

    assert [(r.method, r.url.path) for r in requests] == [
        ("GET", "/vpcs/prod/proxies/payments"),
        ("POST", "/vpcs/prod/proxies/payments/deploy"),
        ("POST", "/vpcs/prod/proxies/payments/reset"),
        ("POST", "/vpcs/prod/proxies/payments/upgrade"),
        ("PUT", "/vpcs/prod/proxies/payments/kms/team-kms"),
        ("DELETE", "/vpcs/prod/proxies/payments/kms/team-kms"),
        ("DELETE", "/vpcs/prod/proxies/payments"),
        ("POST", "/vpcs/default/proxies/payments/deploy"),
    ]


@pytest.mark.asyncio
async def test_update_sends_the_current_proxy_with_the_new_lifetime(serve):
    requests = serve(lambda request: (200, proxy_body(leafCertificateLifetime="24h")))

    await ProxyInstance.update("payments", "12h")

    put = requests[-1]
    assert (put.method, put.url.path) == ("PUT", "/vpcs/default/proxies/payments")
    sent = json.loads(put.content)
    assert sent["metadata"]["name"] == "payments"
    assert sent["spec"]["region"] == "us-pdx-1"
    assert sent["spec"]["leafCertificateLifetime"] == "12h"


@pytest.mark.asyncio
async def test_list_and_list_all(serve):
    requests = serve(lambda request: (200, [proxy_body(), proxy_body(name="default-us-pdx-1")]))

    names = [p.name for p in await ProxyInstance.list()]
    every = await ProxyInstance.list_all()

    assert names == ["payments", "default-us-pdx-1"]
    assert len(every) == 2
    assert [r.url.path for r in requests] == ["/vpcs/default/proxies", "/proxies"]


@pytest.mark.asyncio
async def test_wait_polls_until_the_proxy_leaves_deploying(serve):
    statuses = iter(["DEPLOYING", "DEPLOYING", "DEPLOYED"])
    serve(lambda request: (200, proxy_body(status=next(statuses))))

    proxy = ProxyInstance(as_proxy(proxy_body(status="DEPLOYING")))
    assert (await proxy.wait()).status == "DEPLOYED"


@pytest.mark.asyncio
async def test_wait_times_out(serve):
    serve(lambda request: (200, proxy_body(status="DEPLOYING")))
    proxy = ProxyInstance(as_proxy(proxy_body(status="DEPLOYING")))
    with pytest.raises(TimeoutError):
        await proxy.wait(timeout=0)


def test_sync_create_deploy_wait_delete(serve):
    statuses = iter(["DEACTIVATED", "DEPLOYING", "DEPLOYED", "DELETING"])
    requests = serve(lambda request: (200, proxy_body(status=next(statuses))))

    proxy = SyncProxyInstance.create({"name": "payments", "region": "us-pdx-1"})
    deploying = proxy.deploy()
    assert isinstance(deploying, SyncProxyInstance)
    assert deploying.wait().status == "DEPLOYED"
    assert SyncProxyInstance.delete("payments").status == "DELETING"
    assert [(r.method, r.url.path) for r in requests] == [
        ("POST", "/vpcs/default/proxies"),
        ("POST", "/vpcs/default/proxies/payments/deploy"),
        ("GET", "/vpcs/default/proxies/payments"),
        ("DELETE", "/vpcs/default/proxies/payments"),
    ]


def test_sync_errors_are_proxy_api_errors(serve):
    serve(lambda request: (404, {"error": "Proxy not found", "code": 404}))
    with pytest.raises(ProxyAPIError) as error:
        SyncProxyInstance.get("missing")
    assert error.value.status_code == 404
