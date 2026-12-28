from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.function_runtime import FunctionRuntime
    from ..models.revision_configuration import RevisionConfiguration
    from ..models.trigger import Trigger


T = TypeVar("T", bound="FunctionSpec")


@_attrs_define
class FunctionSpec:
    """Configuration for an MCP server function including runtime settings, transport protocol, and connected integrations

    Attributes:
        enabled (bool | Unset): When false, the function is disabled and will not serve requests Default: True. Example:
            True.
        integration_connections (list[str] | Unset):
        policies (list[str] | Unset):
        public (bool | Unset): When true, the function is publicly accessible without authentication. Only available for
            mk3 generation. Default: False. Example: False.
        region (str | Unset): Region where the function should be deployed (e.g. us-pdx-1, eu-lon-1). If not specified,
            the function is deployed based on policy locations. Example: us-pdx-1.
        revision (RevisionConfiguration | Unset): Revision configuration
        runtime (FunctionRuntime | Unset): Runtime configuration defining how the MCP server function is deployed and
            scaled
        triggers (list[Trigger] | Unset): Triggers to use your agent
    """

    enabled: bool | Unset = True
    integration_connections: list[str] | Unset = UNSET
    policies: list[str] | Unset = UNSET
    public: bool | Unset = False
    region: str | Unset = UNSET
    revision: RevisionConfiguration | Unset = UNSET
    runtime: FunctionRuntime | Unset = UNSET
    triggers: list[Trigger] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        enabled = self.enabled

        integration_connections: list[str] | Unset = UNSET
        if not isinstance(self.integration_connections, Unset):
            integration_connections = self.integration_connections

        policies: list[str] | Unset = UNSET
        if not isinstance(self.policies, Unset):
            policies = self.policies

        public = self.public

        region = self.region

        revision: dict[str, Any] | Unset = UNSET
        if (
            self.revision
            and not isinstance(self.revision, Unset)
            and not isinstance(self.revision, dict)
        ):
            revision = self.revision.to_dict()
        elif self.revision and isinstance(self.revision, dict):
            revision = self.revision

        runtime: dict[str, Any] | Unset = UNSET
        if (
            self.runtime
            and not isinstance(self.runtime, Unset)
            and not isinstance(self.runtime, dict)
        ):
            runtime = self.runtime.to_dict()
        elif self.runtime and isinstance(self.runtime, dict):
            runtime = self.runtime

        triggers: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.triggers, Unset):
            triggers = []
            for componentsschemas_triggers_item_data in self.triggers:
                if type(componentsschemas_triggers_item_data) is dict:
                    componentsschemas_triggers_item = componentsschemas_triggers_item_data
                else:
                    componentsschemas_triggers_item = componentsschemas_triggers_item_data.to_dict()
                triggers.append(componentsschemas_triggers_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if enabled is not UNSET:
            field_dict["enabled"] = enabled
        if integration_connections is not UNSET:
            field_dict["integrationConnections"] = integration_connections
        if policies is not UNSET:
            field_dict["policies"] = policies
        if public is not UNSET:
            field_dict["public"] = public
        if region is not UNSET:
            field_dict["region"] = region
        if revision is not UNSET:
            field_dict["revision"] = revision
        if runtime is not UNSET:
            field_dict["runtime"] = runtime
        if triggers is not UNSET:
            field_dict["triggers"] = triggers

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.function_runtime import FunctionRuntime  # noqa: PLC0415
        from ..models.revision_configuration import RevisionConfiguration  # noqa: PLC0415
        from ..models.trigger import Trigger  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        enabled = d.pop("enabled", UNSET)

        integration_connections = cast(
            list[str], d.pop("integrationConnections", d.pop("integration_connections", UNSET))
        )

        policies = cast(list[str], d.pop("policies", UNSET))

        public = d.pop("public", UNSET)

        region = d.pop("region", UNSET)

        _revision = d.pop("revision", UNSET)
        revision: RevisionConfiguration | Unset
        if isinstance(_revision, Unset):
            revision = UNSET
        else:
            revision = RevisionConfiguration.from_dict(_revision)

        _runtime = d.pop("runtime", UNSET)
        runtime: FunctionRuntime | Unset
        if isinstance(_runtime, Unset):
            runtime = UNSET
        else:
            runtime = FunctionRuntime.from_dict(_runtime)

        triggers = []
        _triggers = d.pop("triggers", UNSET)
        for componentsschemas_triggers_item_data in _triggers or []:
            componentsschemas_triggers_item = Trigger.from_dict(
                componentsschemas_triggers_item_data
            )

            triggers.append(componentsschemas_triggers_item)

        function_spec = cls(
            enabled=enabled,
            integration_connections=integration_connections,
            policies=policies,
            public=public,
            region=region,
            revision=revision,
            runtime=runtime,
            triggers=triggers,
        )

        function_spec.additional_properties = d
        return function_spec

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
