from __future__ import annotations

from time import time
from typing import Any


class TtlCache:
    """Cache de recuperación. Evita re-embeber y re-rankear la misma pregunta
    del mismo rol contra el mismo índice. Invalidar al reindexar."""

    def __init__(self, ttl_seconds: int = 120) -> None:
        self.ttl_seconds = ttl_seconds
        self._data: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        item = self._data.get(key)
        if not item:
            return None
        expires, value = item
        if expires < time():
            self._data.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        self._data[key] = (time() + self.ttl_seconds, value)

    def clear(self) -> None:
        self._data.clear()
