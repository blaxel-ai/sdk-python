import asyncio
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import pytest_asyncio

from blaxel.core.sandbox import SandboxInstance
from tests.helpers import default_labels, unique_name


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewOperations:
    """Test sandbox preview operations."""

    sandbox: SandboxInstance
    sandbox_name: str

    @pytest_asyncio.fixture(autouse=True, scope="class", loop_scope="class")
    async def setup_sandbox(self, request):
        """Set up a sandbox for the test class."""
        request.cls.sandbox_name = unique_name("preview-test")
        # Use nextjs image for preview tests (has a server)
        request.cls.sandbox = await SandboxInstance.create(
            {
                "name": request.cls.sandbox_name,
                "image": "blaxel/nextjs:latest",
                "memory": 4096,
                "ports": [{"target": 3000}],
                "labels": default_labels,
            }
        )

        # Start the dev server
        await request.cls.sandbox.process.exec(
            {
                "command": "npm run dev -- --port 3000",
                "working_dir": "/blaxel/app",
                "wait_for_ports": [3000],
            }
        )

        yield

        # Cleanup
        try:
            await self.sandbox.delete()
        except Exception:
            pass


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewCreate(TestPreviewOperations):
    """Test preview creation operations."""

    async def test_updates_an_existing_preview(self):
        """Test replacing the settings of an existing preview."""
        headers = {"X-Blaxel-Embed-Origins": "https://app.example.com"}
        created = await self.sandbox.previews.create(
            {"metadata": {"name": "update-preview"}, "spec": {"port": 3000, "public": False}}
        )

        spec = created.spec.to_dict()
        spec["responseHeaders"] = headers
        updated = await self.sandbox.previews.update(
            {"metadata": {"name": "update-preview"}, "spec": spec}
        )
        assert updated.name == "update-preview"
        assert updated.url == created.url
        assert updated.spec.to_dict()["responseHeaders"] == headers

        fetched = await self.sandbox.previews.get("update-preview")
        assert fetched.spec.to_dict()["responseHeaders"] == headers
        assert fetched.spec.public is False

        await self.sandbox.previews.delete("update-preview")

    async def test_creates_public_preview(self):
        """Test creating a public preview."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "public-preview"},
                "spec": {
                    "port": 3000,
                    "public": True,
                },
            }
        )

        assert preview.metadata.name == "public-preview"
        assert preview.spec.url is not None
        assert "preview" in preview.spec.url

        await self.sandbox.previews.delete("public-preview")

    async def test_creates_private_preview(self):
        """Test creating a private preview."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "private-preview"},
                "spec": {
                    "port": 3000,
                    "public": False,
                },
            }
        )

        assert preview.metadata.name == "private-preview"
        assert preview.spec.url is not None

        await self.sandbox.previews.delete("private-preview")

    async def test_creates_preview_with_custom_prefix_url(self):
        """Test creating a preview with custom prefix URL."""
        # Prefixes are unique across the workspace, and parallel CI runs share
        # one workspace, so a fixed prefix fails with PREVIEW_URL_IN_USE.
        prefix = unique_name("prefix")
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "prefix-preview"},
                "spec": {
                    "port": 3000,
                    "prefix_url": prefix,
                    "public": True,
                },
            }
        )

        assert prefix in preview.spec.url

        await self.sandbox.previews.delete("prefix-preview")


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewCreateIfNotExists(TestPreviewOperations):
    """Test createIfNotExists operations."""

    async def test_creates_new_preview_if_not_exists(self):
        """Test creating a new preview if it doesn't exist."""
        preview = await self.sandbox.previews.create_if_not_exists(
            {
                "metadata": {"name": "cine-preview"},
                "spec": {
                    "port": 3000,
                    "public": True,
                },
            }
        )

        assert preview.metadata.name == "cine-preview"

        await self.sandbox.previews.delete("cine-preview")

    async def test_returns_existing_preview_if_exists(self):
        """Test returning existing preview if it already exists."""
        # Create first
        await self.sandbox.previews.create(
            {
                "metadata": {"name": "existing-preview"},
                "spec": {"port": 3000, "public": True},
            }
        )

        # Should return existing
        second = await self.sandbox.previews.create_if_not_exists(
            {
                "metadata": {"name": "existing-preview"},
                "spec": {"port": 3000, "public": True},
            }
        )

        assert second.metadata.name == "existing-preview"

        await self.sandbox.previews.delete("existing-preview")


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewGet(TestPreviewOperations):
    """Test preview get operations."""

    async def test_retrieves_existing_preview(self):
        """Test retrieving an existing preview."""
        await self.sandbox.previews.create(
            {
                "metadata": {"name": "get-preview"},
                "spec": {"port": 3000, "public": True},
            }
        )

        preview = await self.sandbox.previews.get("get-preview")

        assert preview.name == "get-preview"
        assert preview.spec.url is not None

        await self.sandbox.previews.delete("get-preview")


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewList(TestPreviewOperations):
    """Test preview list operations."""

    async def test_lists_all_previews(self):
        """Test listing all previews."""
        await self.sandbox.previews.create(
            {
                "metadata": {"name": "list-preview-1"},
                "spec": {"port": 3000, "public": True},
            }
        )
        await self.sandbox.previews.create(
            {
                "metadata": {"name": "list-preview-2"},
                "spec": {"port": 3000, "public": True},
            }
        )

        previews = await self.sandbox.previews.list()

        assert len(previews) >= 2
        names = [p.name for p in previews]
        assert "list-preview-1" in names
        assert "list-preview-2" in names

        await self.sandbox.previews.delete("list-preview-1")
        await self.sandbox.previews.delete("list-preview-2")


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewDelete(TestPreviewOperations):
    """Test preview delete operations."""

    async def test_deletes_preview(self):
        """Test deleting a preview."""
        await self.sandbox.previews.create(
            {
                "metadata": {"name": "delete-preview"},
                "spec": {"port": 3000, "public": True},
            }
        )

        await self.sandbox.previews.delete("delete-preview")

        previews = await self.sandbox.previews.list()
        names = [p.name for p in previews]
        assert "delete-preview" not in names


@pytest.mark.asyncio(loop_scope="class")
class TestPublicPreviewAccess(TestPreviewOperations):
    """Test public preview access."""

    async def test_public_preview_is_accessible_without_token(self):
        """Test that public preview is accessible without token."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "access-public"},
                "spec": {
                    "port": 3000,
                    "public": True,
                },
            }
        )

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(preview.spec.url)
        assert response.status_code == 200

        await self.sandbox.previews.delete("access-public")


@pytest.mark.asyncio(loop_scope="class")
class TestPrivatePreviewTokens(TestPreviewOperations):
    """Test private preview tokens."""

    async def test_private_preview_requires_token(self):
        """Test that private preview requires token."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "token-required"},
                "spec": {
                    "port": 3000,
                    "public": False,
                },
            }
        )

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(preview.spec.url)
        assert response.status_code == 401

        await self.sandbox.previews.delete("token-required")

    async def test_creates_and_uses_preview_token(self):
        """Test creating and using a preview token."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "token-test"},
                "spec": {
                    "port": 3000,
                    "public": False,
                },
            }
        )

        # Create token (expires in 10 minutes)
        expiration = datetime.now(timezone.utc) + timedelta(minutes=10)
        token = await preview.tokens.create(expiration)

        assert token.value is not None

        # Access with token
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(f"{preview.spec.url}?bl_preview_token={token.value}")
        assert response.status_code == 200

        await self.sandbox.previews.delete("token-test")

    async def test_lists_tokens(self):
        """Test listing tokens."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "list-tokens"},
                "spec": {"port": 3000, "public": False},
            }
        )

        expiration = datetime.now(timezone.utc) + timedelta(minutes=10)
        token = await preview.tokens.create(expiration)

        tokens = await preview.tokens.list()

        assert len(tokens) > 0
        assert any(t.value == token.value for t in tokens)

        await self.sandbox.previews.delete("list-tokens")

    async def test_deletes_token(self):
        """Test deleting a token."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "delete-token"},
                "spec": {"port": 3000, "public": False},
            }
        )

        expiration = datetime.now(timezone.utc) + timedelta(minutes=10)
        token = await preview.tokens.create(expiration)

        await preview.tokens.delete(token.value)

        tokens = await preview.tokens.list()
        assert not any(t.value == token.value for t in tokens)

        await self.sandbox.previews.delete("delete-token")


@pytest.mark.asyncio(loop_scope="class")
class TestCORSHeaders(TestPreviewOperations):
    """Test CORS headers."""

    async def test_sets_custom_cors_headers(self):
        """Test setting custom CORS headers."""
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "cors-test"},
                "spec": {
                    "port": 3000,
                    "public": True,
                    "response_headers": {
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
                        "Access-Control-Allow-Headers": "Content-Type, Authorization",
                    },
                },
            }
        )

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.options(
                preview.spec.url,
                headers={
                    "Origin": "https://example.com",
                    "Access-Control-Request-Method": "POST",
                },
            )

        assert response.headers.get("access-control-allow-origin") == "*"

        await self.sandbox.previews.delete("cors-test")


@pytest.mark.asyncio(loop_scope="class")
class TestAsyncDeletion(TestPreviewOperations):
    """Test async deletion of previews."""

    async def test_creates_private_preview_with_15_tokens_and_tests_async_deletion(self):
        """Test creating private preview with 15 tokens and async deletion."""
        print(f"Sandbox name: {self.sandbox.metadata.name}")
        preview = await self.sandbox.previews.create(
            {
                "metadata": {"name": "preview-with-many-tokens"},
                "spec": {"port": 3000, "public": False},
            }
        )
        print(f"Preview created: {preview.metadata.name}")

        expiration = datetime.now(timezone.utc) + timedelta(minutes=10)
        tokens = await asyncio.gather(*[preview.tokens.create(expiration) for _ in range(15)])

        assert len(tokens) == 15
        for token in tokens:
            assert token.value is not None

        listed_tokens = await preview.tokens.list()
        assert len(listed_tokens) >= 15

        await self.sandbox.previews.delete("preview-with-many-tokens")
        with pytest.raises(Exception):
            await self.sandbox.previews.get("preview-with-many-tokens")

        await self.sandbox.previews.create(
            {
                "metadata": {"name": "preview-with-many-tokens"},
                "spec": {"port": 3000, "public": True},
            }
        )
        # A freshly (re)created public preview is eventually consistent at the
        # edge: the first request can return 401 before the config propagates.
        # Poll until it serves instead of asserting on the first request.
        async with httpx.AsyncClient(timeout=60.0) as client:
            status = None
            for _ in range(30):
                try:
                    response = await client.get(preview.spec.url)
                except httpx.HTTPError:
                    # Edge hiccup while the preview propagates: keep polling.
                    await asyncio.sleep(2)
                    continue
                status = response.status_code
                if status == 200:
                    break
                await asyncio.sleep(2)
        assert status == 200

        await self.sandbox.previews.delete("preview-with-many-tokens")


@pytest.mark.asyncio(loop_scope="class")
class TestPreviewRaceConditions(TestPreviewOperations):
    """Test preview race conditions."""

    async def test_creates_preview_then_removes_and_recreates_same_preview(self):
        """Test creating a preview then removing it and recreating the same preview."""

        async def run_test(index: int):
            preview_name = f"preview-race-{index}"
            preview = await self.sandbox.previews.create_if_not_exists(
                {
                    "metadata": {"name": preview_name},
                    "spec": {"port": 3000, "public": True},
                }
            )

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.get(preview.spec.url)
            assert response.status_code == 200

            await self.sandbox.previews.delete(preview_name)

            preview2 = await self.sandbox.previews.create_if_not_exists(
                {
                    "metadata": {"name": preview_name},
                    "spec": {"port": 3000, "public": True},
                }
            )
            async with httpx.AsyncClient(timeout=60.0) as client:
                response2 = await client.get(preview2.spec.url)
            assert response2.status_code == 200, (
                f"Recreated preview {preview_name} at {preview2.spec.url}: "
                f"HTTP {response2.status_code}; "
                f"platform_code={response2.headers.get('x-blaxel-error-code')}; "
                f"dispatch_state={response2.headers.get('x-blaxel-dispatch-state')}; "
                f"body={response2.text[:2000]!r}"
            )

            # Cleanup
            await self.sandbox.previews.delete(preview_name)

        await asyncio.gather(*[run_test(i + 1) for i in range(100)])
