from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="ContentSearchMatch")


@_attrs_define
class ContentSearchMatch:
    """
    Attributes:
        column (int):  Example: 10.
        line (int):  Example: 42.
        path (str):  Example: src/main.go.
        text (str):  Example: const searchText = 'example'.
        context (str | Unset): The matching line with up to contextLines lines before and after it, newline-separated;
            omitted when contextLines is 0 Example: previous line
            current line
            next line.
    """

    column: int
    line: int
    path: str
    text: str
    context: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        column = self.column

        line = self.line

        path = self.path

        text = self.text

        context = self.context

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if column is not UNSET:
            field_dict["column"] = column
        if line is not UNSET:
            field_dict["line"] = line
        if path is not UNSET:
            field_dict["path"] = path
        if text is not UNSET:
            field_dict["text"] = text
        if context is not UNSET:
            field_dict["context"] = context

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T | None:
        if not src_dict:
            return None
        d = dict(src_dict)
        column = d.pop("column", UNSET)

        line = d.pop("line", UNSET)

        path = d.pop("path", UNSET)

        text = d.pop("text", UNSET)

        context = d.pop("context", UNSET)

        content_search_match = cls(
            column=column,
            line=line,
            path=path,
            text=text,
            context=context,
        )

        content_search_match.additional_properties = d
        return content_search_match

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
