import time
from logging import getLogger
from urllib.parse import urlsplit

import httpx

from ..cache import find_from_cache
from ..client import client
from ..client.api.models import get_model
from ..client.models import Error, Model
from ..client.models.model_runtime_generation import ModelRuntimeGeneration
from ..common import settings

logger = getLogger(__name__)

# The gateway answers this before dispatch when its workload is not running.
WORKLOAD_UNAVAILABLE = "WORKLOAD_UNAVAILABLE"
# How long a fallback to the run route is kept before the gateway is checked again.
GATEWAY_RETRY_SECONDS = 60.0
GATEWAY_CHECK_TIMEOUT_SECONDS = 5.0


def _secure_gateway_url(url) -> str | None:
    """The gateway URL from the model's metadata, or None if it is missing or not HTTPS."""
    if not isinstance(url, str) or not url.startswith("https://") or not urlsplit(url).hostname:
        return None
    return url.rstrip("/")


def _is_workload_unavailable(response: httpx.Response) -> bool:
    if response.status_code != 404:
        return False
    if response.headers.get("x-blaxel-error-code") == WORKLOAD_UNAVAILABLE:
        return True
    try:
        error = response.json().get("error")
    except (ValueError, AttributeError):
        return False
    return isinstance(error, dict) and error.get("code") == WORKLOAD_UNAVAILABLE


class BLModel:
    # (env, workspace, model name) -> (parameters, monotonic expiry or None, monotonic stored_at)
    models = {}

    def __init__(self, model_name, **kwargs):
        self.model_name = model_name
        self.kwargs = kwargs

    async def get_parameters(self) -> tuple[str, str, str]:
        workspace = settings.auth.workspace_name
        key = (settings.env, workspace, self.model_name)
        started = time.monotonic()
        cached = self.models.get(key)
        if cached and (cached[1] is None or cached[1] > started):
            # We get the headers in case we need to refresh the token
            settings.auth.get_headers()
            return cached[0]
        model_data = await self._get_model_metadata()
        if not model_data:
            raise Exception(f"Model {self.model_name} not found")
        runtime = model_data.spec and model_data.spec.runtime
        if not runtime:
            raise Exception(f"Model {self.model_name} has no runtime")

        run_route = (
            f"{settings.run_url}/{workspace}/models/{self.model_name}",
            runtime.type_ or "openai",
            runtime.model or self.model_name,
        )
        parameters, expires_at = run_route, None
        if runtime.generation == ModelRuntimeGeneration.MK3:
            gateway = _secure_gateway_url(model_data.metadata.url)
            if gateway is None:
                logger.warning(
                    f"Model {self.model_name} has no secure gateway URL in metadata, "
                    "using the run route"
                )
            elif await self._gateway_is_unavailable(gateway):
                logger.warning(
                    f"Model gateway for {self.model_name} answered {WORKLOAD_UNAVAILABLE}, "
                    f"using the run route for the next {GATEWAY_RETRY_SECONDS:.0f} s"
                )
                expires_at = time.monotonic() + GATEWAY_RETRY_SECONDS
            else:
                # The shared gateway speaks OpenAI and routes by the workspace
                # model name, not by the underlying provider's model ID.
                parameters = (gateway, "openai", self.model_name)
        # A concurrent call that started later may already have stored a newer answer
        # (for example a fallback after the gateway went down): never overwrite it.
        current = self.models.get(key)
        if current and current[2] > started:
            return current[0]
        self.models[key] = (parameters, expires_at, time.monotonic())
        return parameters

    async def _gateway_is_unavailable(self, gateway: str) -> bool:
        """One authenticated GET to the gateway: True only if it says its workload is down.

        Any other answer, including a network error, keeps the gateway, so that real
        errors surface from the inference call instead of being hidden by the fallback.
        """
        try:
            async with httpx.AsyncClient(timeout=GATEWAY_CHECK_TIMEOUT_SECONDS) as http:
                response = await http.get(f"{gateway}/v1/models", headers=settings.headers)
        except httpx.HTTPError as e:
            logger.debug(f"Model gateway check for {self.model_name} failed: {e}")
            return False
        return _is_workload_unavailable(response)

    async def _get_model_metadata(self) -> Model | None:
        cache_data = await find_from_cache("Model", self.model_name)
        if cache_data:
            cached = Model.from_dict(cache_data)
            # A local .cache.yaml must never choose where credentials are sent.
            # Only the API can supply a direct gateway URL.
            runtime = cached.spec.runtime if cached.spec else None
            if runtime and runtime.generation != ModelRuntimeGeneration.MK3:
                return cached

        response = await get_model.asyncio_detailed(client=client, model_name=self.model_name)
        if isinstance(response.parsed, Model):
            return response.parsed
        if response.status_code == 404:
            return None
        detail = ""
        if isinstance(response.parsed, Error):
            detail = f": {response.parsed.message or response.parsed.error}"
        raise Exception(
            f"Could not load model {self.model_name} (HTTP {int(response.status_code)}){detail}"
        )


def bl_model(model_name, **kwargs):
    return BLModel(model_name, **kwargs)


__all__ = ["bl_model"]
