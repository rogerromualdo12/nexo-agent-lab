from __future__ import annotations

from collections import defaultdict, deque


class ShortTermMemory:
    """Memoria de corto plazo: últimos turnos de la sesión.

    Caso de uso: el analista pregunta "¿y el umbral?" después de hablar de
    depósitos en efectivo. Sin esta memoria el router no sabe el referente.
    """

    def __init__(self, maxlen: int = 8) -> None:
        self.maxlen = maxlen
        self._sessions: dict[str, deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=maxlen))

    def append(self, session_id: str, role: str, content: str) -> None:
        self._sessions[session_id].append({"role": role, "content": content})

    def history(self, session_id: str) -> list[dict[str, str]]:
        return list(self._sessions[session_id])

    def as_context(self, session_id: str) -> str:
        turns = self.history(session_id)
        return "\n".join(f"{t['role']}: {t['content']}" for t in turns)
