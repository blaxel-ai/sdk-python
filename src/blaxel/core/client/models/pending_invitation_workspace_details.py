from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.pending_invitation_workspace_details_emails_item import (
        PendingInvitationWorkspaceDetailsEmailsItem,
    )


T = TypeVar("T", bound="PendingInvitationWorkspaceDetails")


@_attrs_define
class PendingInvitationWorkspaceDetails:
    """Workspace details

    Attributes:
        emails (list[PendingInvitationWorkspaceDetailsEmailsItem] | Unset): List of user emails in the workspace
        user_number (float | Unset): Number of users in the workspace
    """

    emails: list[PendingInvitationWorkspaceDetailsEmailsItem] | Unset = UNSET
    user_number: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        emails: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.emails, Unset):
            emails = []
            for emails_item_data in self.emails:
                if type(emails_item_data) is dict:
                    emails_item = emails_item_data
                else:
                    emails_item = emails_item_data.to_dict()
                emails.append(emails_item)

        user_number = self.user_number

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if emails is not UNSET:
            field_dict["emails"] = emails
        if user_number is not UNSET:
            field_dict["user_number"] = user_number

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        from ..models.pending_invitation_workspace_details_emails_item import (
            PendingInvitationWorkspaceDetailsEmailsItem,
        )  # noqa: PLC0415

        if not src_dict:
            return None
        d = dict(src_dict)
        emails = []
        _emails = d.pop("emails", UNSET)
        for emails_item_data in _emails or []:
            emails_item = PendingInvitationWorkspaceDetailsEmailsItem.from_dict(emails_item_data)

            emails.append(emails_item)

        user_number = d.pop("user_number", UNSET)

        pending_invitation_workspace_details = cls(
            emails=emails,
            user_number=user_number,
        )

        pending_invitation_workspace_details.additional_properties = d
        return pending_invitation_workspace_details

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
