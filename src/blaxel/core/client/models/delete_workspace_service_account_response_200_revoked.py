from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="DeleteWorkspaceServiceAccountResponse200Revoked")


@_attrs_define
class DeleteWorkspaceServiceAccountResponse200Revoked:
    """Only with cascade. What was revoked along with this service account.

    Attributes:
        api_keys (list[str] | Unset): IDs of the revoked API keys
        service_accounts (list[str] | Unset): Client IDs of the revoked service accounts
    """

    api_keys: list[str] | Unset = UNSET
    service_accounts: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        api_keys: list[str] | Unset = UNSET
        if not isinstance(self.api_keys, Unset):
            api_keys = self.api_keys

        service_accounts: list[str] | Unset = UNSET
        if not isinstance(self.service_accounts, Unset):
            service_accounts = self.service_accounts

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if api_keys is not UNSET:
            field_dict["api_keys"] = api_keys
        if service_accounts is not UNSET:
            field_dict["service_accounts"] = service_accounts

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        api_keys = cast(list[str], d.pop("api_keys", UNSET))

        service_accounts = cast(list[str], d.pop("service_accounts", UNSET))

        delete_workspace_service_account_response_200_revoked = cls(
            api_keys=api_keys,
            service_accounts=service_accounts,
        )

        delete_workspace_service_account_response_200_revoked.additional_properties = d
        return delete_workspace_service_account_response_200_revoked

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
