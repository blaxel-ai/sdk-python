"""LangGraph Model Integration Tests."""

pytest_plugins = []
import pytest  # noqa: E402

pytest.importorskip("langgraph", reason="langgraph not installed (install with: blaxel[langgraph])")

from blaxel.langgraph import bl_model  # noqa: E402
from tests.integration.model_config import MODEL_NAME  # noqa: E402

TEST_MODELS = [MODEL_NAME]


@pytest.mark.asyncio(loop_scope="class")
class TestBlModel:
    """Test bl_model functionality."""

    @pytest.mark.parametrize("model_name", TEST_MODELS)
    async def test_can_invoke_model(self, model_name: str, model_http_client):
        """Test invoking a model."""
        model = await bl_model(model_name, http_async_client=model_http_client)
        result = await model.ainvoke("Say hello in one word")

        assert result is not None
        assert result.content is not None
        assert isinstance(result.content, str)
