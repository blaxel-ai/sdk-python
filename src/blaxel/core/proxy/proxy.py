"""Dedicated agent proxies.

A proxy belongs to a VPC and runs in one region. It injects workspace secrets into the
outbound requests of the sandboxes that use it (``spec.network.proxy.name`` on the
sandbox). Every region of the default VPC has a default proxy, named
``default-<region>``, listed even before it is deployed.

Dedicated proxies are a preview feature: contact Blaxel to enable it for your workspace.

A proxy's ``status`` is ``DEACTIVATED`` until a deploy is requested (and again after a
reset), ``DEPLOYING`` while it starts, ``DEPLOYED`` once it runs, ``FAILED`` when it
could not be started or stopped running (deploy it again), and ``DELETING`` while it is
being deleted. ``deploy``, ``update``, ``upgrade`` return while the proxy is still
``DEPLOYING``: call :meth:`ProxyInstance.wait` to wait for the result.
"""

import asyncio
import time
from functools import partial
from typing import Any, Callable, Dict, Iterable, List, TypeVar, Union

from ..client.api.default.attach_proxy_kms import asyncio as attach_proxy_kms
from ..client.api.default.attach_proxy_kms import sync as attach_proxy_kms_sync
from ..client.api.default.reset_proxy import asyncio as reset_proxy
from ..client.api.default.reset_proxy import sync as reset_proxy_sync
from ..client.api.vpcs.create_proxy import asyncio as create_proxy
from ..client.api.vpcs.create_proxy import sync as create_proxy_sync
from ..client.api.vpcs.delete_proxy import asyncio as delete_proxy
from ..client.api.vpcs.delete_proxy import sync as delete_proxy_sync
from ..client.api.vpcs.deploy_proxy import asyncio as deploy_proxy
from ..client.api.vpcs.deploy_proxy import sync as deploy_proxy_sync
from ..client.api.vpcs.detach_proxy_kms import asyncio as detach_proxy_kms
from ..client.api.vpcs.detach_proxy_kms import sync as detach_proxy_kms_sync
from ..client.api.vpcs.get_proxy import asyncio as get_proxy
from ..client.api.vpcs.get_proxy import sync as get_proxy_sync
from ..client.api.vpcs.list_all_proxies import asyncio as list_all_proxies
from ..client.api.vpcs.list_all_proxies import sync as list_all_proxies_sync
from ..client.api.vpcs.list_proxies import asyncio as list_proxies
from ..client.api.vpcs.list_proxies import sync as list_proxies_sync
from ..client.api.vpcs.update_proxy import asyncio as update_proxy
from ..client.api.vpcs.update_proxy import sync as update_proxy_sync
from ..client.api.vpcs.upgrade_proxy import asyncio as upgrade_proxy
from ..client.api.vpcs.upgrade_proxy import sync as upgrade_proxy_sync
from ..client.client import client
from ..client.models import Proxy, ProxyMetadata, ProxySpec, Status
from ..client.models.error import Error
from ..client.types import UNSET, Unset
from ..common.settings import settings
from ..errors import _APIError

DEFAULT_VPC = "default"

T = TypeVar("T")

# Statuses a proxy leaves on its own; ``wait`` polls while the proxy is in one of them.
_TRANSITIONAL_STATUSES = {"DEPLOYING"}


class ProxyAPIError(_APIError):
    """Exception raised when the proxy API returns an error."""


def _unset_to_none(value: T | Unset) -> T | None:
    return None if isinstance(value, Unset) else value


def _checked(response, action: str, name: str | None = None) -> Any:
    if isinstance(response, Error):
        raise ProxyAPIError._from_error(response)
    if response is None:
        target = f" {name}" if name else ""
        raise ProxyAPIError(f"Failed to {action} proxy{target}")
    return response


def _status_value(status) -> str | None:
    if status is None or status is UNSET:
        return None
    return status.value if isinstance(status, Status) else str(status)


class ProxyCreateConfiguration:
    """Settings of a proxy to create.

    Args:
        name: Unique identifier for the proxy within the VPC. Must be lowercase
            alphanumeric with hyphens, max 49 characters, and not start with
            ``default-``. Immutable after creation.
        region: Region where the proxy runs (e.g. ``us-pdx-1``, ``eu-lon-1``).
            Fixed at creation. Defaults to ``BL_REGION``.
        vpc_name: VPC the proxy belongs to. Defaults to ``"default"``.
        display_name: Human-readable name for display in the UI. Can contain
            spaces and special characters, max 63 characters.
        egress_gateway: Not supported yet: the API refuses a create that sets it
            until egress gateway support for proxies is released. It will name an
            egress gateway of the same VPC that the proxy's outbound traffic leaves
            through, so upstream services see the gateway's dedicated IP addresses.
            Fixed at creation.
        leaf_certificate_lifetime: How long the certificates the proxy presents
            to sandboxes stay valid before it issues new ones. A duration from
            ``1h`` to ``168h`` (7 days), such as ``12h``. Defaults to ``24h``.
            Changing it on a deployed proxy restarts the proxy, and the
            sandboxes that use it have no network through it until it is
            ``DEPLOYED`` again.
        lock_destinations: When true, an update of a sandbox that uses this
            proxy cannot change the destinations of one of its routing rules
            (``spec.network.proxy.routing``), nor move a rule's secrets to a rule
            with other destinations: the update is refused with 400, and the
            sandbox must be recreated instead. Adding or removing a rule is
            still allowed. Defaults to false. Set at creation.
        session_tags: Keys of sandbox labels to pass as AWS session tags when
            the proxy assumes the IAM role of a customer-managed KMS key for a
            sandbox. When set, the proxy opens one role session per sandbox, and
            each sandbox's own values for these labels become the session's
            tags, so the key policy can scope decrypts with
            ``aws:PrincipalTag``. A sandbox that lacks one of the labels gets no
            session. The role's trust policy must then also allow
            ``sts:TagSession`` for the Blaxel OIDC provider, or every assume
            fails. At most 4 keys. Fixed at creation.
    """

    def __init__(
        self,
        name: str,
        region: str | None = None,
        vpc_name: str | None = None,
        display_name: str | None = None,
        egress_gateway: str | None = None,
        leaf_certificate_lifetime: str | None = None,
        lock_destinations: bool | None = None,
        session_tags: List[str] | None = None,
    ):
        self.name = name
        self.region = region
        self.vpc_name = vpc_name
        self.display_name = display_name
        self.egress_gateway = egress_gateway
        self.leaf_certificate_lifetime = leaf_certificate_lifetime
        self.lock_destinations = lock_destinations
        self.session_tags = session_tags

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProxyCreateConfiguration":
        """Build a configuration from a dict with the same keys as the constructor."""
        if not data.get("name"):
            raise ValueError("Proxy name is required")
        return cls(
            name=data["name"],
            region=data.get("region"),
            vpc_name=data.get("vpc_name"),
            display_name=data.get("display_name"),
            egress_gateway=data.get("egress_gateway"),
            leaf_certificate_lifetime=data.get("leaf_certificate_lifetime"),
            lock_destinations=data.get("lock_destinations"),
            session_tags=data.get("session_tags"),
        )

    def to_proxy(self) -> Proxy:
        """Build the ``Proxy`` body, setting only the fields provided."""
        region = self.region or settings.region
        if not region:
            raise ValueError("Proxy region is required: pass 'region' or set BL_REGION")
        spec_kwargs: Dict[str, Any] = {"region": region}
        if self.egress_gateway is not None:
            spec_kwargs["egress_gateway"] = self.egress_gateway
        if self.leaf_certificate_lifetime is not None:
            spec_kwargs["leaf_certificate_lifetime"] = self.leaf_certificate_lifetime
        if self.lock_destinations is not None:
            spec_kwargs["lock_destinations"] = self.lock_destinations
        if self.session_tags is not None:
            spec_kwargs["session_tags"] = list(self.session_tags)
        metadata_kwargs: Dict[str, Any] = {"name": self.name}
        if self.display_name is not None:
            metadata_kwargs["display_name"] = self.display_name
        return Proxy(metadata=ProxyMetadata(**metadata_kwargs), spec=ProxySpec(**spec_kwargs))


ProxyConfigInput = Union[ProxyCreateConfiguration, Proxy, Dict[str, Any]]


def _to_proxy(config: ProxyConfigInput, vpc_name: str | None) -> tuple[Proxy, str]:
    """The ``Proxy`` body and the VPC to create it in."""
    if isinstance(config, Proxy):
        vpc = vpc_name or _unset_to_none(config.metadata.vpc_name) or DEFAULT_VPC
        return config, vpc
    if isinstance(config, dict):
        config = ProxyCreateConfiguration.from_dict(config)
    if isinstance(config, ProxyCreateConfiguration):
        return config.to_proxy(), vpc_name or config.vpc_name or DEFAULT_VPC
    raise ValueError(
        f"Invalid config type: {type(config)}. Expected ProxyCreateConfiguration, Proxy, or dict."
    )


def _config_name(config: ProxyConfigInput) -> str | None:
    if isinstance(config, Proxy):
        return config.metadata.name
    if isinstance(config, dict):
        return config.get("name")
    if isinstance(config, ProxyCreateConfiguration):
        return config.name
    return None


def _is_conflict(error: ProxyAPIError) -> bool:
    return error.status_code == 409 or error.code in ("409", "PROXY_ALREADY_EXISTS")


def _update_body(current: Proxy, leaf_certificate_lifetime: str) -> Proxy:
    """The current proxy with a new certificate lifetime, the only field an update changes."""
    # A copy through the wire format: deepcopy would duplicate the UNSET sentinel.
    body = Proxy.from_dict(current.to_dict())
    if body is None:
        raise ProxyAPIError(f"Failed to read proxy {current.metadata.name}")
    body.spec.leaf_certificate_lifetime = leaf_certificate_lifetime
    return body


class _ProxyAction:
    """Expose a proxy call on the class, ``ProxyInstance.deploy("name", vpc_name=...)``,
    and on an instance, ``proxy.deploy()``, which uses the instance's name and VPC."""

    def __init__(self, func: Callable):
        self._func = func
        self.__doc__ = func.__doc__

    def __get__(self, instance, owner):
        if instance is None:
            return self._func
        return partial(self._func, instance.name or "", vpc_name=instance.vpc_name)


class _ProxyBase:
    """Fields of a proxy, shared by the async and sync instances."""

    def __init__(self, proxy: Proxy):
        self.proxy = proxy

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, vpc_name={self.vpc_name!r}, status={self.status!r})"

    @property
    def metadata(self) -> ProxyMetadata:
        """Metadata of the proxy: workspace, VPC and name."""
        return self.proxy.metadata

    @property
    def spec(self) -> ProxySpec:
        """Specification of the proxy: its region, optionally the egress gateway it
        leaves from, and the KMS attached to it."""
        return self.proxy.spec

    @property
    def name(self) -> str:
        return self.proxy.metadata.name

    @property
    def display_name(self) -> str | None:
        return _unset_to_none(self.proxy.metadata.display_name)

    @property
    def vpc_name(self) -> str:
        """Name of the VPC this proxy belongs to."""
        return _unset_to_none(self.proxy.metadata.vpc_name) or DEFAULT_VPC

    @property
    def region(self) -> str:
        return self.proxy.spec.region

    @property
    def egress_gateway(self) -> str | None:
        """Egress gateway the proxy's outbound traffic leaves through, or None."""
        return _unset_to_none(self.proxy.spec.egress_gateway)

    @property
    def kms(self) -> List[str]:
        """Names of the KMS attached to the proxy, the only keys it may use to decrypt
        secrets."""
        return list(_unset_to_none(self.proxy.spec.kms) or [])

    @property
    def leaf_certificate_lifetime(self) -> str | None:
        return _unset_to_none(self.proxy.spec.leaf_certificate_lifetime)

    @property
    def lock_destinations(self) -> bool | None:
        return _unset_to_none(self.proxy.spec.lock_destinations)

    @property
    def session_tags(self) -> List[str]:
        return list(_unset_to_none(self.proxy.spec.session_tags) or [])

    @property
    def status(self) -> str | None:
        """``DEACTIVATED``, ``DEPLOYING``, ``DEPLOYED``, ``FAILED`` or ``DELETING``."""
        return _status_value(self.proxy.status)

    @property
    def deployment_id(self) -> str | None:
        """Unique identifier of this proxy, never changed. A proxy deleted and created
        again under the same name gets a new one."""
        return _unset_to_none(self.proxy.deployment_id)

    @property
    def upgrade_available(self) -> bool:
        """True when the proxy is DEPLOYED and runs an older version of the proxy than
        the one the platform deploys today: :meth:`upgrade` restarts it on the current
        version."""
        return bool(_unset_to_none(self.proxy.upgrade_available))


class ProxyInstance(_ProxyBase):
    """A dedicated agent proxy of a VPC, in one region.

    Dedicated proxies are a preview feature: contact Blaxel to enable it for your
    workspace. ``delete``, ``update``, ``deploy``, ``reset``, ``upgrade``,
    ``attach_kms`` and ``detach_kms`` work on the class with a name,
    ``await ProxyInstance.deploy("payments")``, and on an instance,
    ``await proxy.deploy()``. All calls default to the ``"default"`` VPC.

    Example:
        ```python
        proxy = await ProxyInstance.create_if_not_exists(
            {"name": "payments", "region": "us-pdx-1"}
        )
        proxy = await (await proxy.deploy()).wait()
        sandbox = await SandboxInstance.create(
            {
                "name": "agent",
                "region": "us-pdx-1",
                "network": {"proxy": {"name": "payments"}},
            }
        )
        ```
    """

    delete: Any
    update: Any
    deploy: Any
    reset: Any
    upgrade: Any
    attach_kms: Any
    detach_kms: Any

    @classmethod
    async def create(cls, config: ProxyConfigInput, vpc_name: str | None = None) -> "ProxyInstance":
        """Create a proxy in a VPC, in one region. The proxy starts ``DEACTIVATED``:
        :meth:`deploy` it ahead of its first use, or the first sandbox that uses it
        deploys it.

        Args:
            config: A ``ProxyCreateConfiguration``, a dict with the same keys, or a
                full ``Proxy`` model.
            vpc_name: VPC to create the proxy in. Defaults to the configuration's
                ``vpc_name``, then ``"default"``.

        Raises:
            ValueError: When the name or the region is missing.
            ProxyAPIError: When the API refuses the proxy, for example 409 for a
                name already used in the VPC or 400 for an invalid name.
        """
        body, vpc = _to_proxy(config, vpc_name)
        with ProxyAPIError._raised_for_status():
            response = await create_proxy(vpc, client=client, body=body)
        return cls(_checked(response, "create", body.metadata.name))

    @classmethod
    async def create_if_not_exists(
        cls, config: ProxyConfigInput, vpc_name: str | None = None
    ) -> "ProxyInstance":
        """Create a proxy, or return the existing one of that name as it is (the
        requested settings are not applied to it)."""
        try:
            return await cls.create(config, vpc_name=vpc_name)
        except ProxyAPIError as e:
            if not _is_conflict(e):
                raise
            _, vpc = _to_proxy(config, vpc_name)
            return await cls.get(_config_name(config) or "", vpc_name=vpc)

    @classmethod
    async def get(cls, name: str, vpc_name: str = DEFAULT_VPC) -> "ProxyInstance":
        """Get a proxy by name.

        Raises:
            ProxyAPIError: ``status_code`` 404 when the proxy does not exist.
        """
        with ProxyAPIError._raised_for_status():
            response = await get_proxy(vpc_name, name, client=client)
        return cls(_checked(response, "get", name))

    @classmethod
    async def list(cls, vpc_name: str = DEFAULT_VPC) -> List["ProxyInstance"]:
        """List the proxies of a VPC. The default VPC always lists one default proxy
        per region, even before it is deployed."""
        with ProxyAPIError._raised_for_status():
            response = await list_proxies(vpc_name, client=client)
        return [cls(proxy) for proxy in _checked(response, "list")]

    @classmethod
    async def list_all(cls) -> List["ProxyInstance"]:
        """List the proxies of every VPC of the workspace."""
        with ProxyAPIError._raised_for_status():
            response = await list_all_proxies(client=client)
        return [cls(proxy) for proxy in _checked(response, "list")]

    async def refresh(self) -> "ProxyInstance":
        """Read the proxy again and update this instance in place."""
        self.proxy = (await type(self).get(self.name, vpc_name=self.vpc_name)).proxy
        return self

    async def wait(self, timeout: float = 300.0, interval: float = 2.0) -> "ProxyInstance":
        """Wait until the proxy leaves ``DEPLOYING``, and return it.

        The final status is ``DEPLOYED`` on success; check for ``FAILED``.

        Raises:
            TimeoutError: When the proxy is still deploying after ``timeout`` seconds.
        """
        deadline = time.monotonic() + timeout
        await self.refresh()
        while self.status in _TRANSITIONAL_STATUSES:
            if time.monotonic() >= deadline:
                raise TimeoutError(
                    f"Proxy {self.name} still {self.status} after {timeout:.0f} seconds"
                )
            await asyncio.sleep(interval)
            await self.refresh()
        return self


async def _delete(name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Delete a proxy and stop it.

    Refused for a default proxy, while a sandbox uses the proxy, and while its deploy is
    starting (409, retry in a few seconds). When the proxy cannot be stopped it is kept
    with status ``DELETING`` and the call answers 503: send the delete again.
    """
    with ProxyAPIError._raised_for_status():
        response = await delete_proxy(vpc_name, name, client=client)
    return ProxyInstance(_checked(response, "delete", name))


async def _update(
    name: str, leaf_certificate_lifetime: str, vpc_name: str = DEFAULT_VPC
) -> ProxyInstance:
    """Change the proxy's ``leaf_certificate_lifetime``, the only field that can change.

    A DEPLOYED proxy is restarted with the new value and the call returns with status
    ``DEPLOYING``: :meth:`ProxyInstance.wait` for it. While it restarts, the sandboxes
    that use it have no network through it. A proxy never deployed or FAILED keeps the
    value for its next deploy. A proxy deploying or being deleted is refused with 409.
    """
    current = (await ProxyInstance.get(name, vpc_name=vpc_name)).proxy
    body = _update_body(current, leaf_certificate_lifetime)
    with ProxyAPIError._raised_for_status():
        response = await update_proxy(vpc_name, name, client=client, body=body)
    return ProxyInstance(_checked(response, "update", name))


async def _deploy(name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Deploy the proxy ahead of its first use.

    Returns once the deploy is requested, with status ``DEPLOYING``:
    :meth:`ProxyInstance.wait` for ``DEPLOYED`` or ``FAILED``. Deploying a proxy already
    deploying or deployed changes nothing; deploying a FAILED proxy deploys it again.
    """
    with ProxyAPIError._raised_for_status():
        response = await deploy_proxy(vpc_name, name, client=client)
    return ProxyInstance(_checked(response, "deploy", name))


async def _reset(name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Stop the proxy now.

    Its workload is removed, which drops everything it holds in memory (decrypted secret
    values, cached credentials, open connections), and the proxy is kept with its
    settings, ``DEACTIVATED``, until it is deployed again with :meth:`deploy`. The
    sandboxes that use it do not start it again, and their requests through it fail
    until then. A proxy never deployed, or being deleted, answers 409. When the proxy
    could not be stopped yet the call answers 409 ``RESOURCE_BUSY``: send it again.
    """
    with ProxyAPIError._raised_for_status():
        response = await reset_proxy(vpc_name, name, client=client)
    return ProxyInstance(_checked(response, "reset", name))


async def _upgrade(name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Restart a DEPLOYED proxy on the current version of the proxy, when
    ``upgrade_available`` is true.

    Returns with status ``DEPLOYING``: :meth:`ProxyInstance.wait` for the result. While
    it restarts, the sandboxes that use it have no network through it. A proxy that is
    not DEPLOYED is refused with 409.
    """
    with ProxyAPIError._raised_for_status():
        response = await upgrade_proxy(vpc_name, name, client=client)
    return ProxyInstance(_checked(response, "upgrade", name))


async def _attach_kms(name: str, kms_name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Attach a KMS of the workspace to the proxy, which decrypts secrets only with the
    KMS attached to it. Attaching one already attached changes nothing. At most 5."""
    with ProxyAPIError._raised_for_status():
        response = await attach_proxy_kms(vpc_name, name, kms_name, client=client)
    return ProxyInstance(_checked(response, "attach a KMS to", name))


async def _detach_kms(name: str, kms_name: str, vpc_name: str = DEFAULT_VPC) -> ProxyInstance:
    """Detach a KMS from the proxy, which can then no longer decrypt the secrets stored
    with it. Detaching one not attached changes nothing. The default KMS cannot be
    detached from the default proxy of a region."""
    with ProxyAPIError._raised_for_status():
        response = await detach_proxy_kms(vpc_name, name, kms_name, client=client)
    return ProxyInstance(_checked(response, "detach a KMS from", name))


class SyncProxyInstance(_ProxyBase):
    """Synchronous version of :class:`ProxyInstance`."""

    delete: Any
    update: Any
    deploy: Any
    reset: Any
    upgrade: Any
    attach_kms: Any
    detach_kms: Any

    @classmethod
    def create(cls, config: ProxyConfigInput, vpc_name: str | None = None) -> "SyncProxyInstance":
        body, vpc = _to_proxy(config, vpc_name)
        with ProxyAPIError._raised_for_status():
            response = create_proxy_sync(vpc, client=client, body=body)
        return cls(_checked(response, "create", body.metadata.name))

    @classmethod
    def create_if_not_exists(
        cls, config: ProxyConfigInput, vpc_name: str | None = None
    ) -> "SyncProxyInstance":
        try:
            return cls.create(config, vpc_name=vpc_name)
        except ProxyAPIError as e:
            if not _is_conflict(e):
                raise
            _, vpc = _to_proxy(config, vpc_name)
            return cls.get(_config_name(config) or "", vpc_name=vpc)

    @classmethod
    def get(cls, name: str, vpc_name: str = DEFAULT_VPC) -> "SyncProxyInstance":
        with ProxyAPIError._raised_for_status():
            response = get_proxy_sync(vpc_name, name, client=client)
        return cls(_checked(response, "get", name))

    @classmethod
    def list(cls, vpc_name: str = DEFAULT_VPC) -> List["SyncProxyInstance"]:
        with ProxyAPIError._raised_for_status():
            response = list_proxies_sync(vpc_name, client=client)
        return [cls(proxy) for proxy in _checked(response, "list")]

    @classmethod
    def list_all(cls) -> List["SyncProxyInstance"]:
        with ProxyAPIError._raised_for_status():
            response = list_all_proxies_sync(client=client)
        return [cls(proxy) for proxy in _checked(response, "list")]

    def refresh(self) -> "SyncProxyInstance":
        self.proxy = type(self).get(self.name, vpc_name=self.vpc_name).proxy
        return self

    def wait(self, timeout: float = 300.0, interval: float = 2.0) -> "SyncProxyInstance":
        deadline = time.monotonic() + timeout
        self.refresh()
        while self.status in _TRANSITIONAL_STATUSES:
            if time.monotonic() >= deadline:
                raise TimeoutError(
                    f"Proxy {self.name} still {self.status} after {timeout:.0f} seconds"
                )
            time.sleep(interval)
            self.refresh()
        return self


def _delete_sync(name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = delete_proxy_sync(vpc_name, name, client=client)
    return SyncProxyInstance(_checked(response, "delete", name))


def _update_sync(
    name: str, leaf_certificate_lifetime: str, vpc_name: str = DEFAULT_VPC
) -> SyncProxyInstance:
    current = SyncProxyInstance.get(name, vpc_name=vpc_name).proxy
    body = _update_body(current, leaf_certificate_lifetime)
    with ProxyAPIError._raised_for_status():
        response = update_proxy_sync(vpc_name, name, client=client, body=body)
    return SyncProxyInstance(_checked(response, "update", name))


def _deploy_sync(name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = deploy_proxy_sync(vpc_name, name, client=client)
    return SyncProxyInstance(_checked(response, "deploy", name))


def _reset_sync(name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = reset_proxy_sync(vpc_name, name, client=client)
    return SyncProxyInstance(_checked(response, "reset", name))


def _upgrade_sync(name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = upgrade_proxy_sync(vpc_name, name, client=client)
    return SyncProxyInstance(_checked(response, "upgrade", name))


def _attach_kms_sync(name: str, kms_name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = attach_proxy_kms_sync(vpc_name, name, kms_name, client=client)
    return SyncProxyInstance(_checked(response, "attach a KMS to", name))


def _detach_kms_sync(name: str, kms_name: str, vpc_name: str = DEFAULT_VPC) -> SyncProxyInstance:
    with ProxyAPIError._raised_for_status():
        response = detach_proxy_kms_sync(vpc_name, name, kms_name, client=client)
    return SyncProxyInstance(_checked(response, "detach a KMS from", name))


def _bind(cls: type, actions: Iterable[tuple[str, Callable]]) -> None:
    for attr, func in actions:
        setattr(cls, attr, _ProxyAction(func))


for _async_func, _sync_func in (
    (_delete, _delete_sync),
    (_update, _update_sync),
    (_deploy, _deploy_sync),
    (_reset, _reset_sync),
    (_upgrade, _upgrade_sync),
    (_attach_kms, _attach_kms_sync),
    (_detach_kms, _detach_kms_sync),
):
    _sync_func.__doc__ = _async_func.__doc__


_bind(
    ProxyInstance,
    (
        ("delete", _delete),
        ("update", _update),
        ("deploy", _deploy),
        ("reset", _reset),
        ("upgrade", _upgrade),
        ("attach_kms", _attach_kms),
        ("detach_kms", _detach_kms),
    ),
)
_bind(
    SyncProxyInstance,
    (
        ("delete", _delete_sync),
        ("update", _update_sync),
        ("deploy", _deploy_sync),
        ("reset", _reset_sync),
        ("upgrade", _upgrade_sync),
        ("attach_kms", _attach_kms_sync),
        ("detach_kms", _detach_kms_sync),
    ),
)
