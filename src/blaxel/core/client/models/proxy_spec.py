from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ProxySpec")


@_attrs_define
class ProxySpec:
    """Specification of a proxy: its region, optionally the egress gateway it leaves from, and the KMS attached to it

    Attributes:
        region (str): Region where the proxy runs (e.g. us-pdx-1, eu-lon-1). Fixed at creation. Example: us-pdx-1.
        egress_gateway (str | Unset): Not supported yet: a create that sets it is refused. Reserved for the egress
            gateway the proxy will leave from Example: my-egress-gateway.
        kms (list[str] | Unset): Names of the KMS attached to the proxy, the only keys it may use to decrypt secrets.
            Read-only here. Attach one with PUT /vpcs/{vpcName}/proxies/{proxyName}/kms/{kmsName} and detach it with DELETE
            on the same path. The default proxy of a region always has "default". A proxy you create starts with "default",
            which can be detached. At most 5. Example: ["default", "acme-kms"].
        leaf_certificate_lifetime (str | Unset): How long the certificates the proxy presents to sandboxes stay valid
            before it issues new ones. A duration from 1h to 168h (7 days), such as 12h. Defaults to 24h. Changing it on a
            deployed proxy restarts the proxy, and the sandboxes that use it have no network through it until it is DEPLOYED
            again. Example: 24h.
        lock_destinations (bool | Unset): When true, an update of a sandbox that uses this proxy cannot change the
            destinations of one of its routing rules (spec.network.proxy.routing), nor move a rule's secrets to a rule with
            other destinations: the update is refused with 400, and the sandbox must be recreated instead. Adding or
            removing a rule is still allowed. Defaults to false. Set at creation. Example: True.
        session_tags (list[str] | Unset): Keys of sandbox labels to pass as AWS session tags when the proxy assumes the
            IAM role of a customer-managed KMS key for a sandbox. When set, the proxy opens one role session per sandbox,
            and each sandbox's own values for these labels become the session's tags, so the key policy can scope decrypts
            with aws:PrincipalTag. A sandbox that lacks one of the labels gets no session. The role's trust policy must then
            also allow sts:TagSession for the Blaxel OIDC provider, or every assume fails. At most 4 keys. Empty or left
            out: off, one role session per role and region shared by the proxy's sandboxes. Fixed at creation. Example:
            ["team", "env"].
    """

    region: str
    egress_gateway: str | Unset = UNSET
    kms: list[str] | Unset = UNSET
    leaf_certificate_lifetime: str | Unset = UNSET
    lock_destinations: bool | Unset = UNSET
    session_tags: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        region = self.region

        egress_gateway = self.egress_gateway

        kms: list[str] | Unset = UNSET
        if not isinstance(self.kms, Unset):
            kms = self.kms

        leaf_certificate_lifetime = self.leaf_certificate_lifetime

        lock_destinations = self.lock_destinations

        session_tags: list[str] | Unset = UNSET
        if not isinstance(self.session_tags, Unset):
            session_tags = self.session_tags

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "region": region,
            }
        )
        if egress_gateway is not UNSET:
            field_dict["egressGateway"] = egress_gateway
        if kms is not UNSET:
            field_dict["kms"] = kms
        if leaf_certificate_lifetime is not UNSET:
            field_dict["leafCertificateLifetime"] = leaf_certificate_lifetime
        if lock_destinations is not UNSET:
            field_dict["lockDestinations"] = lock_destinations
        if session_tags is not UNSET:
            field_dict["sessionTags"] = session_tags

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        region = d.pop("region")

        egress_gateway = d.pop("egressGateway", d.pop("egress_gateway", UNSET))

        kms = cast(list[str], d.pop("kms", UNSET))

        leaf_certificate_lifetime = d.pop(
            "leafCertificateLifetime", d.pop("leaf_certificate_lifetime", UNSET)
        )

        lock_destinations = d.pop("lockDestinations", d.pop("lock_destinations", UNSET))

        session_tags = cast(list[str], d.pop("sessionTags", d.pop("session_tags", UNSET)))

        proxy_spec = cls(
            region=region,
            egress_gateway=egress_gateway,
            kms=kms,
            leaf_certificate_lifetime=leaf_certificate_lifetime,
            lock_destinations=lock_destinations,
            session_tags=session_tags,
        )

        proxy_spec.additional_properties = d
        return proxy_spec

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
