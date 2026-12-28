from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.proxy_secret_ref import ProxySecretRef
    from ..models.proxy_standby import ProxyStandby
    from ..models.proxy_target_body import ProxyTargetBody
    from ..models.proxy_target_headers import ProxyTargetHeaders
    from ..models.proxy_target_secrets import ProxyTargetSecrets
    from ..models.proxy_target_secrets_ttl import ProxyTargetSecretsTtl


T = TypeVar("T", bound="ProxyTarget")


@_attrs_define
class ProxyTarget:
    """Routing rule that injects headers and body fields into requests matching the given destinations. Use destinations
    ["*"] for a global rule that applies to all proxied traffic.

        Attributes:
            body (ProxyTargetBody | Unset): Body fields to inject into matching requests. Values may contain {{SECRET:name}}
                references resolved from this rule's secrets. Example: {"api_key": "{{SECRET:stripe-key}}"}.
            destinations (list[str] | Unset): Destination domains this rule applies to. Use ["*"] for a global rule that
                matches all destinations. Example: ["api.stripe.com"].
            headers (ProxyTargetHeaders | Unset): Headers to inject into matching requests. Values may contain
                {{SECRET:name}} references resolved from this rule's secrets. Example: {"Authorization": "Bearer
                {{SECRET:stripe-key}}"}.
            secrets (ProxyTargetSecrets | Unset): Named secret values for this routing rule, referenced in headers/body via
                {{SECRET:name}}. Stored encrypted at rest. Write-only: never returned in API responses. Example: {"stripe-key":
                "sk-live-abc123..."}.
            secrets_ttl (ProxyTargetSecretsTtl | Unset): How long the proxy keeps the decrypted value of each of this rule's
                secrets in memory, by secret name. A duration such as 10m or 1h (at most 24h), 0s to decrypt on every request,
                or session to keep it for the life of the sandbox's proxy session. A secret not listed keeps the default, 10m.
                (not yet supported) Example: {"stripe-key": "0s"}.
            standby (ProxyStandby | Unset): Standby behavior applied by the platform proxy while a matching request waits on
                its upstream response headers. Preview: requires the sandbox-standby feature on the workspace (listed by GET
                /features once enabled).
            workspace_secrets (list[ProxySecretRef] | Unset): Workspace secrets this rule injects, each referenced in
                headers/body as {{SECRET:name}}, with how long the proxy keeps its decrypted value in memory. (not yet
                supported)
    """

    body: ProxyTargetBody | Unset = UNSET
    destinations: list[str] | Unset = UNSET
    headers: ProxyTargetHeaders | Unset = UNSET
    secrets: ProxyTargetSecrets | Unset = UNSET
    secrets_ttl: ProxyTargetSecretsTtl | Unset = UNSET
    standby: ProxyStandby | Unset = UNSET
    workspace_secrets: list[ProxySecretRef] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        body: dict[str, Any] | Unset = UNSET
        if self.body and not isinstance(self.body, Unset) and not isinstance(self.body, dict):
            body = self.body.to_dict()
        elif self.body and isinstance(self.body, dict):
            body = self.body

        destinations: list[str] | Unset = UNSET
        if not isinstance(self.destinations, Unset):
            destinations = self.destinations

        headers: dict[str, Any] | Unset = UNSET
        if (
            self.headers
            and not isinstance(self.headers, Unset)
            and not isinstance(self.headers, dict)
        ):
            headers = self.headers.to_dict()
        elif self.headers and isinstance(self.headers, dict):
            headers = self.headers

        secrets: dict[str, Any] | Unset = UNSET
        if (
            self.secrets
            and not isinstance(self.secrets, Unset)
            and not isinstance(self.secrets, dict)
        ):
            secrets = self.secrets.to_dict()
        elif self.secrets and isinstance(self.secrets, dict):
            secrets = self.secrets

        secrets_ttl: dict[str, Any] | Unset = UNSET
        if (
            self.secrets_ttl
            and not isinstance(self.secrets_ttl, Unset)
            and not isinstance(self.secrets_ttl, dict)
        ):
            secrets_ttl = self.secrets_ttl.to_dict()
        elif self.secrets_ttl and isinstance(self.secrets_ttl, dict):
            secrets_ttl = self.secrets_ttl

        standby: dict[str, Any] | Unset = UNSET
        if (
            self.standby
            and not isinstance(self.standby, Unset)
            and not isinstance(self.standby, dict)
        ):
            standby = self.standby.to_dict()
        elif self.standby and isinstance(self.standby, dict):
            standby = self.standby

        workspace_secrets: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.workspace_secrets, Unset):
            workspace_secrets = []
            for workspace_secrets_item_data in self.workspace_secrets:
                if type(workspace_secrets_item_data) is dict:
                    workspace_secrets_item = workspace_secrets_item_data
                else:
                    workspace_secrets_item = workspace_secrets_item_data.to_dict()
                workspace_secrets.append(workspace_secrets_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if body is not UNSET:
            field_dict["body"] = body
        if destinations is not UNSET:
            field_dict["destinations"] = destinations
        if headers is not UNSET:
            field_dict["headers"] = headers
        if secrets is not UNSET:
            field_dict["secrets"] = secrets
        if secrets_ttl is not UNSET:
            field_dict["secretsTtl"] = secrets_ttl
        if standby is not UNSET:
            field_dict["standby"] = standby
        if workspace_secrets is not UNSET:
            field_dict["workspaceSecrets"] = workspace_secrets

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.proxy_secret_ref import ProxySecretRef  # noqa: PLC0415
        from ..models.proxy_standby import ProxyStandby  # noqa: PLC0415
        from ..models.proxy_target_body import ProxyTargetBody  # noqa: PLC0415
        from ..models.proxy_target_headers import ProxyTargetHeaders  # noqa: PLC0415
        from ..models.proxy_target_secrets import ProxyTargetSecrets  # noqa: PLC0415
        from ..models.proxy_target_secrets_ttl import ProxyTargetSecretsTtl  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        _body = d.pop("body", UNSET)
        body: ProxyTargetBody | Unset
        if isinstance(_body, Unset):
            body = UNSET
        else:
            body = ProxyTargetBody.from_dict(_body)

        destinations = cast(list[str], d.pop("destinations", UNSET))

        _headers = d.pop("headers", UNSET)
        headers: ProxyTargetHeaders | Unset
        if isinstance(_headers, Unset):
            headers = UNSET
        else:
            headers = ProxyTargetHeaders.from_dict(_headers)

        _secrets = d.pop("secrets", UNSET)
        secrets: ProxyTargetSecrets | Unset
        if isinstance(_secrets, Unset):
            secrets = UNSET
        else:
            secrets = ProxyTargetSecrets.from_dict(_secrets)

        _secrets_ttl = d.pop("secretsTtl", d.pop("secrets_ttl", UNSET))
        secrets_ttl: ProxyTargetSecretsTtl | Unset
        if isinstance(_secrets_ttl, Unset):
            secrets_ttl = UNSET
        else:
            secrets_ttl = ProxyTargetSecretsTtl.from_dict(_secrets_ttl)

        _standby = d.pop("standby", UNSET)
        standby: ProxyStandby | Unset
        if isinstance(_standby, Unset):
            standby = UNSET
        else:
            standby = ProxyStandby.from_dict(_standby)

        workspace_secrets = []
        _workspace_secrets = d.pop("workspaceSecrets", d.pop("workspace_secrets", UNSET))
        for workspace_secrets_item_data in _workspace_secrets or []:
            workspace_secrets_item = ProxySecretRef.from_dict(workspace_secrets_item_data)

            workspace_secrets.append(workspace_secrets_item)

        proxy_target = cls(
            body=body,
            destinations=destinations,
            headers=headers,
            secrets=secrets,
            secrets_ttl=secrets_ttl,
            standby=standby,
            workspace_secrets=workspace_secrets,
        )

        proxy_target.additional_properties = d
        return proxy_target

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
