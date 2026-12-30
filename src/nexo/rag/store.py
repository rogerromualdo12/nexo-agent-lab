from __future__ import annotations

import json
from pathlib import Path

from nexo.models import Chunk, Classification, ROLE_CLEARANCE, Role
from nexo.rag.textutil import hashing_embed


class VectorStore:
    """Índice vectorial en proceso, con persistencia JSON.

    El contrato es el mismo que Azure AI Search, pgvector, Qdrant o Pinecone:
    upsert de chunks + búsqueda por similitud + filtro de metadata.
    El filtro de clasificación se aplica ANTES del ranking para no filtrar
    documentos restringidos por un score alto.
    """

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self.chunks: list[Chunk] = []
        self.vectors: list[list[float]] = []
        self.index_version = "empty"

    def replace(self, chunks: list[Chunk], index_version: str) -> None:
        self.chunks = chunks
        self.vectors = [hashing_embed(f"{c.heading} {c.text}") for c in chunks]
        self.index_version = index_version
        self.persist()

    def persist(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "index_version": self.index_version,
            "chunks": [c.model_dump(mode="json") for c in self.chunks],
        }
        self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self) -> bool:
        if not self.path or not self.path.exists():
            return False
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        chunks = [Chunk.model_validate(item) for item in payload["chunks"]]
        self.replace(chunks, payload["index_version"])
        return True

    def visible(self, role: Role) -> list[int]:
        allowed = ROLE_CLEARANCE[role]
        return [i for i, chunk in enumerate(self.chunks) if chunk.classification in allowed]

    def allowed_classifications(self, role: Role) -> set[Classification]:
        return ROLE_CLEARANCE[role]
