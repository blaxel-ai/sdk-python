from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.proxy_target import ProxyTarget


T = TypeVar("T", bound="ProxyConfig")


@_attrs_define
class ProxyConfig:
    """Proxy configuration for routing sandbox HTTP traffic through the platform proxy with MITM inspection and per-
    destination header/body injection

        Attributes:
            allowed_domains (list[str] | Unset): List of allowed external domains (allowlist). When set, only these domains
                are reachable. Supports wildcards (e.g. *.s3.amazonaws.com). Example: ["api.stripe.com", "api.openai.com",
                "*.s3.amazonaws.com"].
            bypass (list[str] | Unset): Domains that bypass the proxy entirely via the NO_PROXY directive. Traffic to these
                destinations goes direct, not through the CONNECT tunnel. Supports wildcards. Note that localhost, private
                ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16), 169.254.169.254, .local and .internal are always bypassed by
                default. Example: ["*.s3.amazonaws.com"].
            forbidden_domains (list[str] | Unset): List of forbidden external domains (denylist). When set, all domains
                except these are reachable. Supports wildcards (e.g. *.malware.com). If both allowedDomains and forbiddenDomains
                are set, allowedDomains takes precedence. Example: ["*.malware.com", "evil.example.org"].
            forced (bool | Unset): True when the workspace's proxy mode (runtime.sandbox.proxyMode "forced") put this
                sandbox on the proxy when it was created. The sandbox then runs through the proxy even with no other network
                proxy setting, and has the "proxy" firewall ruleset whatever spec.network.firewall says: its outbound traffic
                that does not go through the proxy is dropped, except to private addresses. An update cannot take it off or give
                it an egress gateway (spec.network.egress.gateway). Its fork to a sandbox is forced too and starts with the same
                firewall; it cannot be forked to an application. Set by the platform.
            logging (bool | Unset): Whether the proxy logs the decrypted requests of this sandbox for inspection. Off by
                default. On a dedicated proxy it also keeps every tunnel of the sandbox decrypted, passthrough included.
                Example: False.
            name (str | Unset): Name of the proxy the sandbox uses, in its own VPC and region. Left out, the sandbox uses
                the default proxy of its region. Preview: dedicated proxies must be enabled for the workspace; contact Blaxel to
                enable them. Example: payments.
            no_proxy (list[str] | Unset): Domains that skip the proxy entirely via the NO_PROXY directive. Same meaning as
                bypass, which it will replace. Supports wildcards. (not yet supported) Example: ["*.s3.amazonaws.com"].
            passthrough (list[str] | Unset): Domains that go through the proxy without being decrypted. The egress policy
                still applies, and no header or body is injected for them. Use it for destinations that pin their certificate.
                Supports wildcards. Applies on a dedicated proxy; the shared proxy decrypts every tunnel. Ignored for a sandbox
                whose rules log requests or rate-limit them, which needs the requests decrypted. Example:
                ["pinned.example.com"].
            routing (list[ProxyTarget] | Unset): Per-destination routing rules with header/body injection and secrets. Use
                destinations ["*"] for global rules that apply to all destinations.
    """

    allowed_domains: list[str] | Unset = UNSET
    bypass: list[str] | Unset = UNSET
    forbidden_domains: list[str] | Unset = UNSET
    forced: bool | Unset = UNSET
    logging: bool | Unset = UNSET
    name: str | Unset = UNSET
    no_proxy: list[str] | Unset = UNSET
    passthrough: list[str] | Unset = UNSET
    routing: list[ProxyTarget] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        allowed_domains: list[str] | Unset = UNSET
        if not isinstance(self.allowed_domains, Unset):
            allowed_domains = self.allowed_domains

        bypass: list[str] | Unset = UNSET
        if not isinstance(self.bypass, Unset):
            bypass = self.bypass

        forbidden_domains: list[str] | Unset = UNSET
        if not isinstance(self.forbidden_domains, Unset):
            forbidden_domains = self.forbidden_domains

        forced = self.forced

        logging = self.logging

        name = self.name

        no_proxy: list[str] | Unset = UNSET
        if not isinstance(self.no_proxy, Unset):
            no_proxy = self.no_proxy

        passthrough: list[str] | Unset = UNSET
        if not isinstance(self.passthrough, Unset):
            passthrough = self.passthrough

        routing: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.routing, Unset):
            routing = []
            for routing_item_data in self.routing:
                if type(routing_item_data) is dict:
                    routing_item = routing_item_data
                else:
                    routing_item = routing_item_data.to_dict()
                routing.append(routing_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if allowed_domains is not UNSET:
            field_dict["allowedDomains"] = allowed_domains
        if bypass is not UNSET:
            field_dict["bypass"] = bypass
        if forbidden_domains is not UNSET:
            field_dict["forbiddenDomains"] = forbidden_domains
        if forced is not UNSET:
            field_dict["forced"] = forced
        if logging is not UNSET:
            field_dict["logging"] = logging
        if name is not UNSET:
            field_dict["name"] = name
        if no_proxy is not UNSET:
            field_dict["noProxy"] = no_proxy
        if passthrough is not UNSET:
            field_dict["passthrough"] = passthrough
        if routing is not UNSET:
            field_dict["routing"] = routing

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.proxy_target import ProxyTarget  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        allowed_domains = cast(list[str], d.pop("allowedDomains", d.pop("allowed_domains", UNSET)))

        bypass = cast(list[str], d.pop("bypass", UNSET))

        forbidden_domains = cast(
            list[str], d.pop("forbiddenDomains", d.pop("forbidden_domains", UNSET))
        )

        forced = d.pop("forced", UNSET)

        logging = d.pop("logging", UNSET)

        name = d.pop("name", UNSET)

        no_proxy = cast(list[str], d.pop("noProxy", d.pop("no_proxy", UNSET)))

        passthrough = cast(list[str], d.pop("passthrough", UNSET))

        routing = []
        _routing = d.pop("routing", UNSET)
        for routing_item_data in _routing or []:
            routing_item = ProxyTarget.from_dict(routing_item_data)

            routing.append(routing_item)

        proxy_config = cls(
            allowed_domains=allowed_domains,
            bypass=bypass,
            forbidden_domains=forbidden_domains,
            forced=forced,
            logging=logging,
            name=name,
            no_proxy=no_proxy,
            passthrough=passthrough,
            routing=routing,
        )

        proxy_config.additional_properties = d
        return proxy_config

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
