from urllib.parse import urlsplit

from ..cache import find_from_cache
from ..client import client
from ..client.api.models import get_model
from ..client.models import Error, Model
from ..client.models.model_runtime_generation import ModelRuntimeGeneration
from ..common import settings


class BLModel:
    models = {}

    def __init__(self, model_name, **kwargs):
        self.model_name = model_name
        self.kwargs = kwargs

    async def get_parameters(self) -> tuple[str, str, str]:
        workspace = settings.auth.workspace_name
        key = (settings.env, workspace, self.model_name)
        if key in self.models:
            # We get the headers in case we need to refresh the token
            settings.auth.get_headers()
            return self.models[key]
        model_data = await self._get_model_metadata()
        if not model_data:
            raise Exception(f"Model {self.model_name} not found")
        runtime = model_data.spec and model_data.spec.runtime
        if not runtime:
            raise Exception(f"Model {self.model_name} has no runtime")

        if runtime.generation == ModelRuntimeGeneration.MK3:
            # The shared gateway speaks OpenAI and routes by the workspace
            # model name, not by the underlying provider's model ID.
            url = model_data.metadata.url
            if (
                not isinstance(url, str)
                or not url.startswith("https://")
                or not urlsplit(url).hostname
            ):
                raise ValueError(f"Model {self.model_name} has no secure gateway URL in metadata")
            parameters = (url.rstrip("/"), "openai", self.model_name)
        else:
            url = f"{settings.run_url}/{workspace}/models/{self.model_name}"
            parameters = (url, runtime.type_ or "openai", runtime.model)
        self.models[key] = parameters
        return parameters

    async def _get_model_metadata(self) -> Model | None:
        cache_data = await find_from_cache("Model", self.model_name)
        if cache_data:
            cached = Model.from_dict(cache_data)
            # A local .cache.yaml must never choose where credentials are sent.
            # Only the API can supply a direct gateway URL.
            if cached.spec.runtime and cached.spec.runtime.generation != ModelRuntimeGeneration.MK3:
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
