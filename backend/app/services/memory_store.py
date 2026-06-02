from __future__ import annotations

from collections.abc import Iterable
from copy import deepcopy
from itertools import count
from threading import Lock
from typing import Any


class InMemoryStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._sequences: dict[str, count] = {}
        self._data: dict[str, dict[int, dict[str, Any]]] = {}

    def next_id(self, bucket: str) -> int:
        with self._lock:
            if bucket not in self._sequences:
                self._sequences[bucket] = count(1)
            return next(self._sequences[bucket])

    def list(self, bucket: str) -> list[dict[str, Any]]:
        items = self._data.get(bucket, {})
        return [deepcopy(item) for item in items.values()]

    def filter(self, bucket: str, **criteria: Any) -> list[dict[str, Any]]:
        items = self.list(bucket)
        return [
            item
            for item in items
            if all(item.get(key) == value for key, value in criteria.items() if value is not None)
        ]

    def get(self, bucket: str, item_id: int) -> dict[str, Any] | None:
        item = self._data.get(bucket, {}).get(item_id)
        return deepcopy(item) if item else None

    def save(self, bucket: str, item_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            if bucket not in self._data:
                self._data[bucket] = {}
            self._data[bucket][item_id] = deepcopy(payload)
            return deepcopy(self._data[bucket][item_id])

    def exists(self, bucket: str, item_id: int) -> bool:
        return item_id in self._data.get(bucket, {})

    def extend(self, bucket: str, items: Iterable[dict[str, Any]], id_key: str = "id") -> None:
        for item in items:
            self.save(bucket, int(item[id_key]), item)

    def clear(self) -> None:
        with self._lock:
            self._sequences.clear()
            self._data.clear()


store = InMemoryStore()
