from __future__ import annotations

from pathlib import Path

from nexo.config import settings
from nexo.memory.cache import TtlCache
from nexo.models import RetrievedChunk, Role
from nexo.observability.telemetry import telemetry
from nexo.rag.ground import citations_from, is_grounded
from nexo.rag.ingest import ingest_corpus
from nexo.rag.rerank import rerank
from nexo.rag.retrieve import hybrid_retrieve
from nexo.rag.store import VectorStore


class RagPipeline:
    def __init__(self, store: VectorStore | None = None, cache: TtlCache | None = None) -> None:
        self.store = store or VectorStore(settings.store_dir / "index.json")
        self.cache = cache or TtlCache(settings.cache_ttl_seconds)
        self.lineage: dict = {}

    def bootstrap(self, corpus_dir: Path | None = None) -> dict:
        corpus_dir = corpus_dir or (settings.data_dir / "corpus")
        self.lineage = ingest_corpus(
            corpus_dir,
            self.store,
            lineage_path=settings.store_dir / "lineage.json",
        )
        self.cache.clear()
        return self.lineage

    def search(self, query: str, role: Role, k: int = 4) -> tuple[list[RetrievedChunk], bool]:
        cache_key = f"{role.value}:{self.store.index_version}:{query.strip().lower()}:{k}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            telemetry.incr("cache_hits")
            return cached, True
        with telemetry.span("rag.search", role=role.value, k=k):
            retrieved = hybrid_retrieve(self.store, query, role, k=8)
            ranked = rerank(query, retrieved, k=k)
        self.cache.set(cache_key, ranked)
        return ranked, False

    def citations(self, chunks: list[RetrievedChunk]):
        return citations_from(chunks)

    def grounded(self, answer: str, chunks: list[RetrievedChunk]) -> bool:
        return is_grounded(answer, chunks)
