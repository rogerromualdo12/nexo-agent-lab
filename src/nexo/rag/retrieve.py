from __future__ import annotations

from nexo.models import RetrievedChunk, Role
from nexo.rag.store import VectorStore
from nexo.rag.textutil import bm25_scores, cosine, hashing_embed


def hybrid_retrieve(store: VectorStore, query: str, role: Role, k: int = 8) -> list[RetrievedChunk]:
    """Recuperación híbrida: vectorial + BM25 fusionados con Reciprocal Rank Fusion.

    Caso de uso: "ROS" es un acrónimo exacto (léxico gana) mientras que
    "avisar a cumplimiento por un depósito raro" es semántico (vector gana).
    """
    visible = store.visible(role)
    if not visible:
        return []
    query_vec = hashing_embed(query)
    vector_ranked = sorted(
        visible,
        key=lambda i: cosine(query_vec, store.vectors[i]),
        reverse=True,
    )
    visible_texts = [store.chunks[i].text + " " + store.chunks[i].heading for i in visible]
    bm25 = bm25_scores(query, visible_texts)
    lexical_ranked = [idx for _, idx in sorted(zip(bm25, visible, strict=True), reverse=True)]

    rrf: dict[int, float] = {}
    for rank, idx in enumerate(vector_ranked, start=1):
        rrf[idx] = rrf.get(idx, 0) + 1 / (60 + rank)
    for rank, idx in enumerate(lexical_ranked, start=1):
        rrf[idx] = rrf.get(idx, 0) + 1 / (60 + rank)

    fused = sorted(rrf, key=rrf.get, reverse=True)[:k]
    results = []
    for rank, idx in enumerate(fused, start=1):
        results.append(
            RetrievedChunk(
                chunk=store.chunks[idx],
                score=round(rrf[idx], 6),
                retriever="hybrid-rrf",
                rank=rank,
            )
        )
    return results
