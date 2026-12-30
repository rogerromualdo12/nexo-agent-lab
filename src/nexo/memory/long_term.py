from __future__ import annotations

import json
from pathlib import Path

from nexo.models import utcnow


class LongTermMemory:
    """Memoria de largo plazo y personalización.

    Guarda preferencias estables: canal habitual, productos que opera el
    usuario, idioma. No guarda PII de clientes. En producción iría a
    Cosmos DB, PostgreSQL o Redis con TTL y control de acceso.
    """

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self._data: dict[str, dict] = {}
        if path and path.exists():
            self._data = json.loads(path.read_text(encoding="utf-8"))

    def remember(self, user_id: str, key: str, value: str) -> None:
        profile = self._data.setdefault(user_id, {"facts": {}, "updated_at": None})
        profile["facts"][key] = value
        profile["updated_at"] = utcnow().isoformat()
        self._persist()

    def profile(self, user_id: str) -> dict:
        return self._data.get(user_id, {"facts": {}})

    def as_context(self, user_id: str) -> str:
        facts = self.profile(user_id).get("facts", {})
        if not facts:
            return ""
        return "Preferencias: " + ", ".join(f"{k}={v}" for k, v in facts.items())

    def _persist(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
