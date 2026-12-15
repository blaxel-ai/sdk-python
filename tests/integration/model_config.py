"""Use a named OpenAI-compatible model from the integration workspace."""

import os

MODEL_NAME = os.environ.get("BL_TEST_MODEL", "").strip() or "sandbox-openai"
