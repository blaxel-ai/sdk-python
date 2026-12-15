"""Integration test for a fork the API rejects.

The fork endpoint answers a rejection with ``{"code", "message", "status_code"}``.
The SDK must raise a SandboxAPIError carrying that message; it used to raise
``KeyError: 'error'`` while parsing the body as the generic ``Error`` model.
"""

import pytest
import pytest_asyncio

from blaxel.core import SandboxAPIError, SandboxInstance
from tests.helpers import (
    default_image,
    default_labels,
    default_region,
    skip_unless_generation_mk31,
    unique_name,
)


@pytest.mark.asyncio(loop_scope="class")
class TestSandboxForkErrors:
    source_name = unique_name("fork-err-src")

    @pytest_asyncio.fixture(autouse=True)
    async def cleanup(self):
        yield
        try:
            await SandboxInstance.delete(TestSandboxForkErrors.source_name)
        except Exception:
            pass

    async def test_rejected_fork_raises_sandbox_api_error_with_the_message(self):
        await skip_unless_generation_mk31("forks")

        source = await SandboxInstance.create(
            {
                "name": TestSandboxForkErrors.source_name,
                "image": default_image,
                "region": default_region,
                "labels": default_labels,
            }
        )

        # Sandbox names are capped at 49 characters.
        with pytest.raises(SandboxAPIError) as excinfo:
            await source.fork("f" * 60)

        assert excinfo.value.status_code == 400
        assert "too long" in str(excinfo.value)
