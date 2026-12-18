"""Volume templates built from a source: archives the hosts unpack, then a build command."""

from typing import Any, Dict, List, Union

from ..client.api.volume_templates.create_volume_template import asyncio as create_volume_template
from ..client.api.volume_templates.create_volume_template import (
    sync as create_volume_template_sync,
)
from ..client.api.volume_templates.delete_volume_template import asyncio as delete_volume_template
from ..client.api.volume_templates.delete_volume_template import (
    sync as delete_volume_template_sync,
)
from ..client.api.volume_templates.get_volume_template import asyncio as get_volume_template
from ..client.api.volume_templates.get_volume_template import sync as get_volume_template_sync
from ..client.api.volume_templates.list_volume_templates import asyncio as list_volume_templates
from ..client.api.volume_templates.list_volume_templates import (
    sync as list_volume_templates_sync,
)
from ..client.api.volume_templates.update_volume_template import asyncio as update_volume_template
from ..client.api.volume_templates.update_volume_template import (
    sync as update_volume_template_sync,
)
from ..client.client import client
from ..client.models import Metadata, VolumeTemplate, VolumeTemplateSource, VolumeTemplateSpec
from ..client.types import UNSET
from ..errors import _APIError


class VolumeTemplateAPIError(_APIError):
    """Exception raised when the volume templates API returns an error."""


SourceLike = Union[VolumeTemplateSource, Dict[str, Any]]
TemplateConfig = Union[VolumeTemplate, Dict[str, Any]]


def _source(source: SourceLike) -> VolumeTemplateSource:
    if isinstance(source, VolumeTemplateSource):
        return source
    if isinstance(source, dict):
        return VolumeTemplateSource.from_dict(source)
    raise ValueError(f"Invalid source type: {type(source)}. Expected VolumeTemplateSource or dict.")


def _template(config: TemplateConfig) -> VolumeTemplate:
    """A ``VolumeTemplate`` from a dict ``{name, source, display_name?, labels?, description?}``."""
    if isinstance(config, VolumeTemplate):
        return config
    if not isinstance(config, dict):
        raise ValueError(f"Invalid config type: {type(config)}. Expected VolumeTemplate or dict.")
    name = config.get("name")
    if not name:
        raise ValueError("Volume template name is required")
    if config.get("source") is None:
        raise ValueError("Volume template source is required")
    return VolumeTemplate(
        metadata=Metadata(
            name=name,
            display_name=config.get("display_name") or name,
            labels=config.get("labels") or UNSET,
        ),
        spec=VolumeTemplateSpec(
            description=config.get("description") or UNSET,
            source=_source(config["source"]),
        ),
    )


def _name_of(config: TemplateConfig) -> str:
    template = _template(config)
    return template.metadata.name


def _is_conflict(e: VolumeTemplateAPIError) -> bool:
    return e.status_code == 409 or e.code in ["409", "RESOURCE_ALREADY_EXISTS"]


def _with_source(current: VolumeTemplate, source: SourceLike) -> VolumeTemplate:
    spec = current.spec if current.spec else VolumeTemplateSpec()
    spec.source = _source(source)
    return VolumeTemplate(metadata=current.metadata, spec=spec)


class VolumeTemplateInstance:
    """A volume template built from a source.

    A host builds the template the first time a sandbox on it uses it, and
    keeps it for the next ones: nothing is built when the template is created.
    Use it for an ephemeral volume of a sandbox, ``{"name": ..., "mount_path":
    ..., "type": "ephemeral", "size_mb": ..., "template": "<name>"}``, where
    ``size_mb`` is how much the sandbox can write on top of the template's data.

    The size of every version of every template counts against the account's
    ``volume_template_total_max_size`` quota.

    Example:
        ```python
        template = await VolumeTemplateInstance.create_if_not_exists({
            "name": "node-modules",
            "source": {
                "image": "blaxel/base-image:latest",
                "command": ["sh", "-c", "chown -R 1000:1000 /data"],
                "size": 10240,
                "files": [{
                    "name": "deps.tar.zst",
                    "url": "https://example.com/deps.tar.zst",
                    "size": 734003200,
                    "extract": "tar.zst",
                }],
            },
        })
        ```
    """

    def __init__(self, template: VolumeTemplate):
        self.template = template

    @property
    def metadata(self):
        """Template metadata: name, display name, labels, timestamps."""
        return self.template.metadata

    @property
    def spec(self):
        """Template settings: ``source``, ``description``, ``default_size``."""
        return self.template.spec

    @property
    def state(self):
        """State when fetched: ``latest_version``, ``version_count``, ``status``."""
        return self.template.state

    @property
    def name(self) -> str:
        """Template name, as used in a volume's ``template``."""
        return self.template.metadata.name

    @property
    def source(self):
        """Source of the template's current version, or None."""
        return self.template.spec.source if self.template.spec else None

    @property
    def latest_version(self):
        """Name of the current version: ``"<name>:<latest_version>"`` pins it."""
        return self.template.state.latest_version if self.template.state else None

    @classmethod
    async def create(cls, config: TemplateConfig) -> "VolumeTemplateInstance":
        """Create a template from a source.

        Args:
            config: A dict ``{name, source, display_name?, labels?, description?}``
                (``source``: ``image``, ``command``, ``size`` in MB and optional
                ``files``), or a full ``VolumeTemplate`` model.

        Raises:
            VolumeTemplateAPIError: HTTP 409 when the name is taken, 400 for
                an invalid source.
            QuotaExceededError: When the template, version or storage quota is full.
        """
        with VolumeTemplateAPIError._raised_for_status():
            response = await create_volume_template(client=client, body=_template(config))
        return cls(response)

    @classmethod
    async def get(cls, template_name: str) -> "VolumeTemplateInstance":
        """Get a template by name (``VolumeTemplateAPIError`` 404 when there is none)."""
        with VolumeTemplateAPIError._raised_for_status():
            response = await get_volume_template(volume_template_name=template_name, client=client)
        return cls(response)

    @classmethod
    async def list(cls) -> List["VolumeTemplateInstance"]:
        """List the workspace's templates."""
        with VolumeTemplateAPIError._raised_for_status():
            response = await list_volume_templates(client=client)
        return [cls(t) for t in response or []]

    @classmethod
    async def update(cls, template_name: str, source: SourceLike) -> "VolumeTemplateInstance":
        """Replace a template's source.

        A source that differs from every existing version becomes a new
        version and the template's current one; sandboxes already created keep
        the version they were created with.
        """
        current = await cls.get(template_name)
        with VolumeTemplateAPIError._raised_for_status():
            response = await update_volume_template(
                volume_template_name=template_name,
                client=client,
                body=_with_source(current.template, source),
            )
        return cls(response)

    @classmethod
    async def delete(cls, template_name: str) -> VolumeTemplate:
        """Delete a template and every version of it."""
        with VolumeTemplateAPIError._raised_for_status():
            return await delete_volume_template(volume_template_name=template_name, client=client)

    @classmethod
    async def create_if_not_exists(cls, config: TemplateConfig) -> "VolumeTemplateInstance":
        """Create a template, or return the existing one as it is.

        A different ``source`` in ``config`` is not applied: use :meth:`update`.
        """
        try:
            return await cls.create(config)
        except VolumeTemplateAPIError as e:
            if _is_conflict(e):
                return await cls.get(_name_of(config))
            raise


class SyncVolumeTemplateInstance:
    """Synchronous :class:`VolumeTemplateInstance`."""

    def __init__(self, template: VolumeTemplate):
        self.template = template

    metadata = VolumeTemplateInstance.metadata
    spec = VolumeTemplateInstance.spec
    state = VolumeTemplateInstance.state
    name = VolumeTemplateInstance.name
    source = VolumeTemplateInstance.source
    latest_version = VolumeTemplateInstance.latest_version

    @classmethod
    def create(cls, config: TemplateConfig) -> "SyncVolumeTemplateInstance":
        """Create a template from a source. See :meth:`VolumeTemplateInstance.create`."""
        with VolumeTemplateAPIError._raised_for_status():
            response = create_volume_template_sync(client=client, body=_template(config))
        return cls(response)

    @classmethod
    def get(cls, template_name: str) -> "SyncVolumeTemplateInstance":
        """Get a template by name."""
        with VolumeTemplateAPIError._raised_for_status():
            response = get_volume_template_sync(volume_template_name=template_name, client=client)
        return cls(response)

    @classmethod
    def list(cls) -> List["SyncVolumeTemplateInstance"]:
        """List the workspace's templates."""
        with VolumeTemplateAPIError._raised_for_status():
            response = list_volume_templates_sync(client=client)
        return [cls(t) for t in response or []]

    @classmethod
    def update(cls, template_name: str, source: SourceLike) -> "SyncVolumeTemplateInstance":
        """Replace a template's source. See :meth:`VolumeTemplateInstance.update`."""
        current = cls.get(template_name)
        with VolumeTemplateAPIError._raised_for_status():
            response = update_volume_template_sync(
                volume_template_name=template_name,
                client=client,
                body=_with_source(current.template, source),
            )
        return cls(response)

    @classmethod
    def delete(cls, template_name: str) -> VolumeTemplate:
        """Delete a template and every version of it."""
        with VolumeTemplateAPIError._raised_for_status():
            return delete_volume_template_sync(volume_template_name=template_name, client=client)

    @classmethod
    def create_if_not_exists(cls, config: TemplateConfig) -> "SyncVolumeTemplateInstance":
        """Create a template, or return the existing one as it is."""
        try:
            return cls.create(config)
        except VolumeTemplateAPIError as e:
            if _is_conflict(e):
                return cls.get(_name_of(config))
            raise
