from __future__ import annotations

from typing import Protocol


class LLM(Protocol):
    name: str

    def complete(self, system: str, user: str) -> tuple[str, float]:
        """Devuelve (texto, costo_usd estimado)."""
