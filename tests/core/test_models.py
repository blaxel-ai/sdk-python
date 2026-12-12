"""Tests for models functionality."""

import asyncio
from http import HTTPStatus
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from blaxel.core import models as models_module
from blaxel.core.client.models import Model
from blaxel.core.client.types import Response
from blaxel.core.models import BLModel, bl_model


@pytest.mark.asyncio
async def test_bl_model_creation():
    """Test model creation."""
    model = bl_model("gpt-4o-mini")
    assert model.model_name == "gpt-4o-mini"
    assert isinstance(model.kwargs, dict)


def _gateway_answer(status, body=None, headers=None):
    request = httpx.Request("GET", "https://gateway.example/v1/models")
    return httpx.Response(status, json=body or {}, headers=headers or {}, request=request)


WORKLOAD_DOWN_BODY = {"error": {"code": "WORKLOAD_UNAVAILABLE", "status": 404}}


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
@patch("blaxel.core.models.find_from_cache")
@patch("blaxel.core.models.get_model.asyncio_detailed")
async def test_mk3_routes_by_workspace_and_model_alias(get_model, cache, settings, monkeypatch):
    """The framework sends credentials to the workspace gateway, not a locally cached URL."""
    monkeypatch.setattr(BLModel, "models", {})
    check = AsyncMock(return_value=False)
    monkeypatch.setattr(BLModel, "_gateway_is_unavailable", check)
    runtime = {"generation": "mk3", "type": "anthropic", "model": "provider-model"}
    cache.return_value = {
        "metadata": {"name": "chat", "url": "https://untrusted.example"},
        "spec": {"runtime": runtime},
    }
    for workspace in ("first", "second"):
        settings.auth.workspace_name = workspace
        gateway = f"https://mdl-model-gateway-{workspace}.bl.run"
        model = Model.from_dict(
            {"metadata": {"name": "chat", "url": gateway + "/"}, "spec": {"runtime": runtime}}
        )
        get_model.return_value = Response(HTTPStatus.OK, b"", {}, model)
        assert await bl_model("chat").get_parameters() == (gateway, "openai", "chat")
        assert await bl_model("chat").get_parameters() == (gateway, "openai", "chat")
    assert get_model.await_count == 2
    assert check.await_count == 2


@pytest.mark.asyncio
@patch("blaxel.core.models.find_from_cache")
@patch("blaxel.core.models.get_model.asyncio_detailed")
async def test_cached_model_with_empty_spec_loads_from_the_api(get_model, cache):
    """A .cache.yaml entry with an empty spec falls through to the API."""
    cache.return_value = {"metadata": {"name": "chat"}, "spec": {}}
    model = Model.from_dict({"metadata": {"name": "chat"}, "spec": {"runtime": {"type": "openai"}}})
    get_model.return_value = Response(HTTPStatus.OK, b"", {}, model)
    assert await bl_model("chat")._get_model_metadata() is model
    assert get_model.await_count == 1


def _mk3_model(url):
    metadata = {"name": "chat"}
    if url is not None:
        metadata["url"] = url
    runtime = {"generation": "mk3", "type": "openai", "model": "gpt-4o-mini"}
    return Model.from_dict({"metadata": metadata, "spec": {"runtime": runtime}})


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
@pytest.mark.parametrize("url", [None, "", "http://insecure.example"])
async def test_mk3_without_a_secure_gateway_url_uses_the_run_route(settings, url, monkeypatch):
    """No usable gateway URL: fall back to the run route, never send credentials over HTTP."""
    monkeypatch.setattr(BLModel, "models", {})
    settings.run_url = "https://run.blaxel.dev"
    settings.auth.workspace_name = "ws"
    monkeypatch.setattr(BLModel, "_get_model_metadata", AsyncMock(return_value=_mk3_model(url)))
    check = AsyncMock()
    monkeypatch.setattr(BLModel, "_gateway_is_unavailable", check)
    assert await bl_model("chat").get_parameters() == (
        "https://run.blaxel.dev/ws/models/chat",
        "openai",
        "gpt-4o-mini",
    )
    check.assert_not_awaited()


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
async def test_mk3_falls_back_to_the_run_route_while_the_gateway_is_down(settings, monkeypatch):
    """404 WORKLOAD_UNAVAILABLE from the gateway: use the run route, check again after a while."""
    monkeypatch.setattr(BLModel, "models", {})
    settings.run_url = "https://run.blaxel.dev"
    settings.auth.workspace_name = "ws"
    metadata = AsyncMock(return_value=_mk3_model("https://gateway.example/"))
    monkeypatch.setattr(BLModel, "_get_model_metadata", metadata)
    get = AsyncMock(return_value=_gateway_answer(404, WORKLOAD_DOWN_BODY))
    monkeypatch.setattr(httpx.AsyncClient, "get", get)
    clock = [1000.0]
    monkeypatch.setattr("blaxel.core.models.time.monotonic", lambda: clock[0])

    run_route = ("https://run.blaxel.dev/ws/models/chat", "openai", "gpt-4o-mini")
    assert await bl_model("chat").get_parameters() == run_route
    assert get.await_args.args[0] == "https://gateway.example/v1/models"
    # Within the retry window the fallback is reused without another check.
    assert await bl_model("chat").get_parameters() == run_route
    assert get.await_count == 1

    # Once the window has passed and the gateway is back, it is used again.
    clock[0] += models_module.GATEWAY_RETRY_SECONDS + 1
    get.return_value = _gateway_answer(200, {"data": []})
    assert await bl_model("chat").get_parameters() == ("https://gateway.example", "openai", "chat")
    assert get.await_count == 2
    assert await bl_model("chat").get_parameters() == ("https://gateway.example", "openai", "chat")
    assert get.await_count == 2


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
async def test_an_older_gateway_check_does_not_overwrite_a_newer_fallback(settings, monkeypatch):
    """Two lookups finish out of order: the later fallback stays cached, not the older success."""
    monkeypatch.setattr(BLModel, "models", {})
    settings.run_url = "https://run.blaxel.dev"
    settings.auth.workspace_name = "ws"
    metadata = AsyncMock(return_value=_mk3_model("https://gateway.example/"))
    monkeypatch.setattr(BLModel, "_get_model_metadata", metadata)
    clock = [1000.0]
    monkeypatch.setattr("blaxel.core.models.time.monotonic", lambda: clock[0])
    slow_up_may_finish = asyncio.Event()

    async def check(self, gateway):
        if check.calls == 0:  # the first lookup sees the gateway up, but answers last
            check.calls += 1
            await slow_up_may_finish.wait()
            return False
        return True  # the second lookup, started later, sees it down

    check.calls = 0
    monkeypatch.setattr(BLModel, "_gateway_is_unavailable", check)

    slow = asyncio.create_task(bl_model("chat").get_parameters())
    await asyncio.sleep(0)
    clock[0] += 1
    run_route = ("https://run.blaxel.dev/ws/models/chat", "openai", "gpt-4o-mini")
    assert await bl_model("chat").get_parameters() == run_route
    clock[0] += 1
    slow_up_may_finish.set()
    assert await slow == run_route
    assert await bl_model("chat").get_parameters() == run_route


@pytest.mark.parametrize(
    ("answer", "unavailable"),
    [
        (_gateway_answer(404, WORKLOAD_DOWN_BODY), True),
        (_gateway_answer(404, {}, {"x-blaxel-error-code": "WORKLOAD_UNAVAILABLE"}), True),
        (_gateway_answer(404, {"error": {"code": "RESOURCE_NOT_FOUND"}}), False),
        (_gateway_answer(503, WORKLOAD_DOWN_BODY), False),
        (_gateway_answer(401, {"error": {"code": "AUTHENTICATION_REQUIRED"}}), False),
        (_gateway_answer(200, {"data": []}), False),
    ],
)
def test_only_a_404_workload_unavailable_counts_as_gateway_down(answer, unavailable):
    assert models_module._is_workload_unavailable(answer) is unavailable


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
async def test_gateway_check_network_error_keeps_the_gateway(settings, monkeypatch):
    """A network error is not proof the gateway is down: keep it so the real error surfaces."""
    monkeypatch.setattr(
        httpx.AsyncClient, "get", AsyncMock(side_effect=httpx.ConnectError("refused"))
    )
    assert await bl_model("chat")._gateway_is_unavailable("https://gateway.example") is False


@pytest.mark.asyncio
async def test_bl_model_with_kwargs():
    """Test model creation with additional kwargs."""
    kwargs = {"temperature": 0.7, "max_tokens": 100}
    model = bl_model("gpt-4o-mini", **kwargs)

    assert model.model_name == "gpt-4o-mini"
    assert model.kwargs == kwargs


@pytest.mark.asyncio
async def test_bl_model_different_models():
    """Test different model names."""
    models = [
        "gpt-4o-mini",
        "claude-3-5-sonnet",
        "xai-grok-beta",
        "cohere-command-r-plus",
        "gemini-2-0-flash",
        "deepseek-chat",
        "mistral-large-latest",
        "cerebras-llama-4-scout-17b",
    ]

    for model_name in models:
        model = bl_model(model_name)
        assert model.model_name == model_name


@pytest.mark.asyncio
async def test_bl_model_cache():
    """Test model caching functionality."""
    model = bl_model("gpt-4o-mini")

    # Test that models class attribute exists for caching
    assert hasattr(model, "models")
    assert isinstance(model.models, dict)


@pytest.mark.asyncio
async def test_bl_model_metadata_method():
    """Test model metadata retrieval method."""
    model = bl_model("gpt-4o-mini")

    # Test that _get_model_metadata method exists
    assert hasattr(model, "_get_model_metadata")
    assert callable(getattr(model, "_get_model_metadata"))


# Note: Framework conversion methods (to_langchain, to_llamaindex, etc.)
# are available in the framework-specific modules, not in the core model
