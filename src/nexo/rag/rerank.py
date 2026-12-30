from __future__ import annotations

from nexo.models import RetrievedChunk
from nexo.rag.textutil import tokenize


def rerank(query: str, candidates: list[RetrievedChunk], k: int = 4) -> list[RetrievedChunk]:
    """Re-ranking ligero: overlap léxico + boost por encabezado.

    Un cross-encoder real (bge-reranker, Cohere Rerank, Azure semantic ranker)
    reemplaza esta función sin cambiar el orquestador.
    """
    q = set(tokenize(query))
    scored: list[tuple[float, RetrievedChunk]] = []
    for item in candidates:
        text_tokens = set(tokenize(item.chunk.text + " " + item.chunk.heading + " " + item.chunk.title))
        overlap = len(q & text_tokens) / (len(q) or 1)
        heading_boost = 0.15 if q & set(tokenize(item.chunk.heading)) else 0
        score = item.score + overlap + heading_boost
        scored.append((score, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    reranked = []
    for rank, (score, item) in enumerate(scored[:k], start=1):
        reranked.append(item.model_copy(update={"score": round(score, 6), "rank": rank, "retriever": "rerank"}))
    return reranked
