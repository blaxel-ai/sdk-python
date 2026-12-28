# Blaxel Python SDK

<!-- org-standards:begin (managed by blaxel-ai/devstack, edits inside this block are overwritten) -->

## Company guardrails

These rules apply to every agent and every human working in a blaxel-ai repository. They win over anything else in this repo's AGENTS.md. If a task needs to break one, stop and ask a human first.

### Network

- Never bind a server to `0.0.0.0` or `::` by default. Default to `127.0.0.1`, and make a wider bind an explicit, documented setting.
- Never expose an API, admin page, debug endpoint, metrics endpoint or dev server without authentication by default. Open access must be an explicit opt-in, reviewed in the PR.
- Never disable TLS verification, CORS checks or auth middleware to make something work.

### Secrets and data

- Never commit secrets, tokens, keys or `.env` files. Read secrets from the environment or the secret manager.
- Never print secrets or customer data (emails, workspace or sandbox names, hostnames, headers, tokens) in logs, errors, PRs or chat. Log opaque IDs, and strip newlines from user input before logging it.
- Never forward platform credentials (Blaxel API keys, JWTs, proxy tokens, webhook secrets) to customer workloads, other tenants or API responses. Strip them at the boundary, verify the TLS peer before sending a token, and keep secrets out of `repr`/`str`.
- Never read `.env` or `.env.*` files unless a human asks for that exact file.

### Dev environment

- To test a PR on dev in a repo with `.github/workflows/deploy-to-dev.yml`, add the `deploy-to-dev` label instead of merging into `develop` by hand. How it works and when it can't: `.org-standards/deploy-to-dev.md`.

### Changes

- Never push to `main` or `master` directly. Work on a branch and open a PR.
- Never force-push a shared branch or rewrite its history.
- Never run destructive commands (dropping data, deleting cloud resources, `git reset --hard` on shared work) without a human's explicit go-ahead.
- Never add a dependency without checking it is maintained and needed.
- Every fix ships a regression test that CI actually runs: add new packages to the test list, give Linux-only tests a build tag, and do not stub the code under test.
- Docs and README examples run as written: handle the error path, state version requirements, use the real API names.
- A version bump updates `CHANGELOG` (every released version, with upgrade notes) and the lockfile in the same PR.
- `AGENTS.md` is the only place for agent rules: `CLAUDE.md` is a real file that imports it with `@AGENTS.md` (not a symlink), there are no Cursor- or Claude-only rule files, and `AGENTS.md` stays under 32 KiB so Codex reads all of it.
- When a repo has `.github/workflows/actions.lock` and you add a workflow or change a `uses:` line, run `gh actions-lock` (install: `gh extension install github/gh-actions-lock`) and commit the lockfile.

<!-- org-standards:end -->

Python SDK for the Blaxel platform. The main package is `blaxel.core`, with framework integrations in `blaxel.langgraph`, `blaxel.llamaindex`, `blaxel.openai`, `blaxel.crewai`, `blaxel.googleadk`, `blaxel.livekit`, `blaxel.pydantic`, and `blaxel.telemetry`.

## Repository structure

```
src/blaxel/
  core/
    client/                Auto-generated controlplane API client (api/, models/)
    sandbox/
      client/              Auto-generated sandbox API client (api/, models/)
      default/             Async sandbox subsystems
        drive.py           Drive mount/unmount operations
        filesystem.py      File read/write/search operations
        network.py         Port proxying (fetch)
        process.py         Process exec/logs/streaming
        codegen.py         Code editing (fastapply, reranking)
        preview.py         Preview management (control plane)
        session.py         Session management (control plane)
        sandbox.py         SandboxInstance - main entry point
        interpreter.py     CodeInterpreter (Jupyter)
        system.py          System upgrade
        action.py          Base class for all sandbox actions
      sync/                Synchronous versions of all sandbox subsystems
      types.py             Shared types (SandboxConfiguration, SessionWithToken, etc.)
    common/                Settings, logger, auth
    drive/                 DriveInstance (control plane CRUD)
    volume/                VolumeInstance (control plane CRUD)
    proxy/                 ProxyInstance (dedicated agent proxies, control plane CRUD)
    image/                 ImageInstance (image builds)
    jobs/                  JobInstance (job management)
    agents/                Agent helpers
    models/                Model gateway integrations
    tools/                 MCP tool helpers
    mcp/                   MCP server support
  langgraph/               LangGraph integration
  llamaindex/              LlamaIndex integration
  openai/                  OpenAI integration
  crewai/                  CrewAI integration
  googleadk/               Google ADK integration
  livekit/                 LiveKit integration
  pydantic/                Pydantic AI integration
  telemetry/               Telemetry support
tests/
  integration/core/sandbox/  Integration tests (requires BL_WORKSPACE + BL_API_KEY)
  integration/core/jobs/     Job integration tests
  integration/core/image/    Image integration tests
  integration/<framework>/   Framework-specific integration tests
```

## Code conventions

### Python
- Python 3.10+ with type hints throughout
- Uses `attrs` for data classes in generated code
- Uses `httpx` for HTTP clients (async and sync)
- snake_case for all naming (variables, functions, modules)
- No `print()` in library code -- use `logging` module

### Auto-generated code
- Files under `client/api/` and `client/models/` are auto-generated by `openapi-python-client`
- **Never edit generated files manually** -- they are overwritten on regeneration
- Regenerate with `make sdk-sandbox` or `make sdk-controlplane` (see `/regenerate-sdk` skill)
- Wrapper code (e.g. `drive.py`) should import and call functions from the generated `api/` modules, not make raw `httpx` calls

### Sandbox subsystem pattern
Every sandbox subsystem (async) follows this pattern:
```python
from ...common.settings import settings
from ..client.api.<module>.<endpoint> import asyncio as <function_name>
from ..client.client import Client
from ..client.models import ErrorResponse, SomeRequest, SomeResponse
from ..types import SandboxConfiguration
from .action import SandboxAction


class SandboxFoo(SandboxAction):
    def __init__(self, sandbox_config: SandboxConfiguration):
        super().__init__(sandbox_config)

    async def do_something(self) -> SomeResponse:
        client = Client(
            base_url=self.url,
            headers={**settings.headers, **self.sandbox_config.headers},
        )

        async with client:
            response = await some_function(client=client, body=request)
            if response is None:
                raise Exception("Failed to do something")
            if isinstance(response, ErrorResponse):
                raise Exception(f"Operation failed: {response.error}")
            return response
```

The sync version follows the same pattern with:
- `from .action import SyncSandboxAction`
- `with client:` instead of `async with client:`
- `sync` import instead of `asyncio` from the generated module

Key points:
- Extend `SandboxAction` (or `SyncSandboxAction`) for access to `self.url` and `self.sandbox_config`
- `self.url` respects `force_url` (for local dev / session-based access)
- Create a `Client` instance with `base_url` and merged headers
- Do NOT use raw `httpx.AsyncClient` directly or construct headers manually

### Exports
- All public types and classes must be re-exported through `sandbox/__init__.py`
- Async classes live in `sandbox/default/`, sync classes in `sandbox/sync/`
- Each sub-package has its own `__init__.py` with explicit `__all__`

### Testing
- Every feature must ship with an integration test exercising it against the real API
- An integration test must run in **under 1 minute**. If it inherently takes longer
  (e.g. waiting on async backend behavior), gate it behind a dedicated environment
  variable so it is skipped by default and only runs when that variable is set:
  ```python
  import os
  import pytest

  @pytest.mark.skipif(
      not os.environ.get("RUN_SLOW_TESTS"),
      reason="slow test; set RUN_SLOW_TESTS=1 to enable",
  )
  ```
- Opt-in variables currently in use:
  - `RUN_SLOW_TESTS=1`: tests that wait on slow backend behavior (TTLs, snapshots, archives)
  - `RUN_CUSTOM_DOMAIN_TESTS=1`: `tests/integration/core/customdomains/`, which creates
    (and deletes) custom domains in the tested workspace
  - `RUN_PROXY_RESOURCE_TESTS=1`: `tests/integration/core/proxy/`, which creates (and deletes)
    dedicated proxies, a preview feature the tested workspace must have enabled
  - `BL_TEST_EGRESS_GATEWAY=<name>`: with the above, also runs the proxy egress gateway case
    against that gateway, already deployed in the default VPC of `BL_REGION`
- Integration tests require `BL_WORKSPACE` and `BL_API_KEY` environment variables
- Use helpers from `tests/helpers.py` (`unique_name`, `default_labels`, `default_image`, etc.)
- Always label test resources with `default_labels` for automatic cleanup
- Always clean up sandboxes in class-level `cleanup` fixtures
- Run with: `uv run pytest tests/integration/core/sandbox/<file>.py -v -s`

### Linting and formatting
```bash
uv run ruff check --fix    # lint
uv run ruff format         # format
```

### Building
```bash
make build    # injects git commit hash into pyproject.toml
```

### SDK regeneration
```bash
make sdk                # both sandbox + controlplane
make sdk-sandbox        # sandbox only
make sdk-controlplane   # controlplane only
```
