"""LlamaIndex Model Integration Tests."""

pytest_plugins = []
import pytest  # noqa: E402

pytest.importorskip(
    "llama_index", reason="llama-index not installed (install with: blaxel[llamaindex])"
)

from llama_index.core.llms import ChatMessage  # type: ignore[import-not-found]

from blaxel.llamaindex import bl_model  # noqa: E402
from tests.integration.model_config import MODEL_NAME  # noqa: E402

TEST_MODELS = [MODEL_NAME]


@pytest.mark.asyncio(loop_scope="class")
class TestBlModel:
    """Test bl_model functionality."""

    @pytest.mark.parametrize("model_name", TEST_MODELS)
    async def test_can_chat_with_model(self, model_name: str):
        """Test chatting with a model."""
        # temperature=1: the default model is a reasoning model that only
        # accepts the default temperature (1); LlamaIndex otherwise defaults to 0.1.
        model = await bl_model(model_name, temperature=1)
        result = await model.achat([ChatMessage(role="user", content="Say hello in one word")])

        assert result is not None
        assert result.message is not None
        assert result.message.content is not None
