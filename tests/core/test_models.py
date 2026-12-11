"""Tests for models functionality."""

from http import HTTPStatus
from unittest.mock import AsyncMock, patch

import pytest

from blaxel.core.client.models import Model
from blaxel.core.client.types import Response
from blaxel.core.models import BLModel, bl_model


@pytest.mark.asyncio
async def test_bl_model_creation():
    """Test model creation."""
    model = bl_model("gpt-4o-mini")
    assert model.model_name == "gpt-4o-mini"
    assert isinstance(model.kwargs, dict)


@pytest.mark.asyncio
@patch("blaxel.core.models.settings")
@patch("blaxel.core.models.find_from_cache")
@patch("blaxel.core.models.get_model.asyncio_detailed")
async def test_mk3_routes_by_workspace_and_model_alias(get_model, cache, settings, monkeypatch):
    """The framework sends credentials to the workspace gateway, not a locally cached URL."""
    monkeypatch.setattr(BLModel, "models", {})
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


@pytest.mark.asyncio
@pytest.mark.parametrize("url", [None, "", "http://insecure.example"])
async def test_mk3_requires_a_secure_gateway_url(url, monkeypatch):
    monkeypatch.setattr(BLModel, "models", {})
    metadata = {"name": "chat"}
    if url is not None:
        metadata["url"] = url
    model = Model.from_dict({"metadata": metadata, "spec": {"runtime": {"generation": "mk3"}}})
    monkeypatch.setattr(BLModel, "_get_model_metadata", AsyncMock(return_value=model))
    with pytest.raises(ValueError, match="gateway URL"):
        await bl_model("chat").get_parameters()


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
