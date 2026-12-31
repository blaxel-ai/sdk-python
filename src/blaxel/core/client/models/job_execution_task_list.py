from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..pagination import split_list_response
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.job_execution_task import JobExecutionTask
    from ..models.pagination_meta import PaginationMeta


T = TypeVar("T", bound="JobExecutionTaskList")


@_attrs_define
class JobExecutionTaskList:
    """Cursor-paginated list of an execution's tasks. Tasks are derived from event history; pagination slices the in-memory
    list and the cursor is a base64-JSON offset bound to (workspace, job, execution).

        Attributes:
            data (list[JobExecutionTask] | Unset): Page of execution tasks.
            meta (PaginationMeta | Unset): Pagination metadata returned alongside a page of listing results. Always present
                on listing endpoints starting with API version 2026-04-28.
    """

    data: list[JobExecutionTask] | Unset = UNSET
    meta: PaginationMeta | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        data: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.data, Unset):
            data = []
            for data_item_data in self.data:
                if type(data_item_data) is dict:
                    data_item = data_item_data
                else:
                    data_item = data_item_data.to_dict()
                data.append(data_item)

        meta: dict[str, Any] | Unset = UNSET
        if self.meta and not isinstance(self.meta, Unset) and not isinstance(self.meta, dict):
            meta = self.meta.to_dict()
        elif self.meta and isinstance(self.meta, dict):
            meta = self.meta

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if data is not UNSET:
            field_dict["data"] = data
        if meta is not UNSET:
            field_dict["meta"] = meta

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any] | list[Any]) -> T | None:
        from ..models.job_execution_task import JobExecutionTask  # noqa: PLC0415
        from ..models.pagination_meta import PaginationMeta  # noqa: PLC0415

        _data, _meta, additional_properties = split_list_response(src_dict)
        if not _data and not additional_properties and isinstance(_meta, Unset):
            return None
        d = {"data": _data, "meta": _meta}
        data = []
        _data = d.pop("data", UNSET)
        for data_item_data in _data or []:
            data_item = JobExecutionTask.from_dict(data_item_data)

            data.append(data_item)

        _meta = d.pop("meta", UNSET)
        meta: PaginationMeta | Unset
        if isinstance(_meta, Unset):
            meta = UNSET
        else:
            meta = PaginationMeta.from_dict(_meta)

        job_execution_task_list = cls(
            data=data,
            meta=meta,
        )

        job_execution_task_list.additional_properties = additional_properties
        return job_execution_task_list

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def _paginated_items(self) -> list[Any]:
        if isinstance(self.data, Unset) or self.data is None:
            return []
        return self.data

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, int | slice):
            return self._paginated_items()[key]
        return self.additional_properties[key]

    def __iter__(self):
        return iter(self._paginated_items())

    def __len__(self) -> int:
        return len(self._paginated_items())

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
