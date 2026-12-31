ARGS:= $(wordlist 2,$(words $(MAKECMDGOALS)),$(MAKECMDGOALS))

# Get git commit hash automatically
GIT_COMMIT := $(shell git rev-parse HEAD 2>/dev/null || echo "unknown")
GIT_COMMIT_SHORT := $(shell git rev-parse --short HEAD 2>/dev/null || echo "unknown")

# The generator needs Python 3.11+ while the SDK venv may be 3.10: run it with uvx,
# at the version pinned in pyproject.toml. The definitions sync workflow overrides
# OPENAPI_PYTHON_CLIENT and RUFF with tools installed from a hash-locked file.
RUFF ?= uv run ruff
OPENAPI_PYTHON_CLIENT ?= uvx --python ">=3.11" --from "$(shell grep -o 'openapi-python-client==[0-9.]*' pyproject.toml)" openapi-python-client

install:
	uv sync --refresh --force-reinstall --group test --group dev

# Set SANDBOX_DEFINITION / CONTROLPLANE_DEFINITION to a spec file already on disk to
# generate from it instead of downloading the latest one (the definitions sync workflow
# downloads pinned specs itself).
SANDBOX_DEFINITION ?=
CONTROLPLANE_DEFINITION ?=

sdk-sandbox:
ifeq ($(SANDBOX_DEFINITION),)
	@echo "Downloading sandbox definition from blaxel-ai/sandbox"
	@curl -H "Authorization: token $$(gh auth token)" \
		-H "Accept: application/vnd.github.v3.raw" \
		-o ./definition.yml \
		https://api.github.com/repos/blaxel-ai/sandbox/contents/sandbox-api/docs/openapi.yml?ref=main
endif
	rm -rf src/blaxel/core/sandbox/client/api src/blaxel/core/sandbox/client/models
	$(OPENAPI_PYTHON_CLIENT) generate \
		--path=$(or $(SANDBOX_DEFINITION),definition.yml) \
		--output-path=./tmp-sdk-sandbox \
		--overwrite \
		--custom-template-path=./templates \
		--config=./openapi-python-client.yml
	cp -r ./tmp-sdk-sandbox/blaxel/* ./src/blaxel/core/sandbox/client
	rm -rf ./tmp-sdk-sandbox
	# openapi-python-client emits `_kwargs["content"] = body.payload` for a raw (octet-stream)
	# string body, which fails at call time on a str: send the string itself.
	find src/blaxel/core/sandbox/client/api -name '*.py' \
		-exec sed -i.bak 's/_kwargs\["content"\] = body\.payload$$/_kwargs["content"] = body/' {} \; -exec rm -f {}.bak \;
	$(RUFF) format src/blaxel/core/sandbox/client
	$(RUFF) check --fix src/blaxel/core/sandbox/client

sdk-controlplane:
ifeq ($(CONTROLPLANE_DEFINITION),)
	@echo "Downloading controlplane definition from blaxel-ai/controlplane"
	@curl -H "Authorization: token $$(gh auth token)" \
		-H "Accept: application/vnd.github.v3.raw" \
		-o ./definition.yml \
		https://api.github.com/repos/blaxel-ai/controlplane/contents/api/api/definitions/controlplane.yml?ref=main
endif
	rm -rf src/blaxel/core/client/api src/blaxel/core/client/models
	$(OPENAPI_PYTHON_CLIENT) generate \
		--path=$(or $(CONTROLPLANE_DEFINITION),definition.yml) \
		--output-path=./tmp-sdk-python \
		--overwrite \
		--custom-template-path=./templates \
		--config=./openapi-python-client.yml
	cp -r ./tmp-sdk-python/blaxel/* ./src/blaxel/core/client
	rm -rf ./tmp-sdk-python
	$(RUFF) format src/blaxel/core/client
	$(RUFF) check --fix src/blaxel/core/client

sdk: sdk-sandbox sdk-controlplane

# Build with commit hash injection
build:
	@echo "🔨 Building Python SDK with commit: $(GIT_COMMIT_SHORT)"
	@echo "💉 Injecting commit hash into pyproject.toml"
	@if [ -f pyproject.toml ]; then \
		if grep -q "^\[tool\.blaxel\]" pyproject.toml; then \
			sed -i.bak 's/^commit = .*/commit = "$(GIT_COMMIT)"/' pyproject.toml && rm pyproject.toml.bak; \
		else \
			echo "" >> pyproject.toml; \
			echo "[tool.blaxel]" >> pyproject.toml; \
			echo 'commit = "$(GIT_COMMIT)"' >> pyproject.toml; \
		fi; \
	fi
	@echo "✅ Build completed with commit: $(GIT_COMMIT_SHORT)"

# Clean build artifacts and reset pyproject.toml
clean:
	@echo "🧹 Cleaning build artifacts"
	@git checkout pyproject.toml 2>/dev/null || true
	@rm -rf dist/ build/ *.egg-info/
	@echo "✅ Clean completed"

doc:
	rm -rf docs
	uv run pdoc blaxel src/* -o docs --force --skip-errors

lint:
	uv run ruff check --fix

tag:
	git checkout main
	git pull origin main
	git tag -a v$(ARGS) -m "Release v$(ARGS)"
	git push origin v$(ARGS)

test:
	uv sync --group test
	uv run pytest tests/ -v --ignore=tests/integration/ --ignore=tests/sandbox/integration/

FRAMEWORK_DIRS := llamaindex langgraph openai livekit crewai pydantic googleadk
IGNORE_FRAMEWORK := $(foreach dir,$(FRAMEWORK_DIRS),--ignore=tests/integration/$(dir)/)

test-integration:
	uv run pytest tests/integration/ $(IGNORE_FRAMEWORK) -s

test-integration-%:
	uv run --extra $* pytest tests/integration/$*/ -s

install-dev:
	uv sync --group test
	pip install -e .

%:
	@:

.PHONY: sdk
