from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.status import Status
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.proxy_metadata import ProxyMetadata
    from ..models.proxy_spec import ProxySpec


T = TypeVar("T", bound="Proxy")


@_attrs_define
class Proxy:
    """Dedicated agent proxy of a VPC, in one region. It injects workspace secrets into the outbound requests of the
    sandboxes that use it. Every region of the default VPC has a default proxy, named default-<region>, listed even
    before it is deployed. Its status is DEACTIVATED until a deploy is requested, while the workspace turns its proxies
    off (workspace setting runtime.sandbox.proxyMode "off") and once it is reset (until it is deployed again), DEPLOYING
    while it starts, DEPLOYED once it runs, FAILED when it could not be started or stopped running (deploy it again),
    DELETING while it is being deleted. A DEPLOYED proxy with upgradeAvailable runs an older version of the proxy than
    the one deployed today: upgrade it to restart it on the current version.

        Attributes:
            metadata (ProxyMetadata): Metadata of a proxy: workspace, VPC and name
            spec (ProxySpec): Specification of a proxy: its region, optionally the egress gateway it leaves from, and the
                KMS attached to it
            deployment_id (str | Unset): Unique identifier of this proxy, made when its row is first stored and never
                changed. A proxy deleted and created again under the same name gets a new one. It is the deployment of the OIDC
                subject the proxy's tokens carry, so a trust policy can name this proxy alone. Example:
                3f1c2a9e-8b4d-4e2a-9c51-7d0e6b2f4a18.
            status (Status | Unset): Deployment status of a resource deployed on Blaxel
            upgrade_available (bool | Unset): True when the proxy is DEPLOYED and runs an older version of the proxy than
                the one the platform deploys today. Upgrade the proxy to restart it on the current version (read-only, computed)
    """

    metadata: ProxyMetadata
    spec: ProxySpec
    deployment_id: str | Unset = UNSET
    status: Status | Unset = UNSET
    upgrade_available: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        if type(self.metadata) is dict:
            metadata = self.metadata
        else:
            metadata = self.metadata.to_dict()

        if type(self.spec) is dict:
            spec = self.spec
        else:
            spec = self.spec.to_dict()

        deployment_id = self.deployment_id

        status: str | Unset = UNSET
        if not isinstance(self.status, Unset):
            status = self.status.value

        upgrade_available = self.upgrade_available

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "metadata": metadata,
                "spec": spec,
            }
        )
        if deployment_id is not UNSET:
            field_dict["deploymentId"] = deployment_id
        if status is not UNSET:
            field_dict["status"] = status
        if upgrade_available is not UNSET:
            field_dict["upgradeAvailable"] = upgrade_available

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.proxy_metadata import ProxyMetadata  # noqa: PLC0415
        from ..models.proxy_spec import ProxySpec  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        metadata = ProxyMetadata.from_dict(d.pop("metadata"))

        spec = ProxySpec.from_dict(d.pop("spec"))

        deployment_id = d.pop("deploymentId", d.pop("deployment_id", UNSET))

        _status = d.pop("status", UNSET)
        status: Status | Unset
        if isinstance(_status, Unset) or _status == "":
            status = UNSET
        else:
            status = Status(_status)

        upgrade_available = d.pop("upgradeAvailable", d.pop("upgrade_available", UNSET))

        proxy = cls(
            metadata=metadata,
            spec=spec,
            deployment_id=deployment_id,
            status=status,
            upgrade_available=upgrade_available,
        )

        proxy.additional_properties = d
        return proxy

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
