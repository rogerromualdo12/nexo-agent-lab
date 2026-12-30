from __future__ import annotations

from nexo.models import Citation, RetrievedChunk
from nexo.rag.textutil import tokenize


def citations_from(chunks: list[RetrievedChunk]) -> list[Citation]:
    citations = []
    seen = set()
    for item in chunks:
        if item.chunk.chunk_id in seen:
            continue
        seen.add(item.chunk.chunk_id)
        citations.append(
            Citation(
                doc_id=item.chunk.doc_id,
                chunk_id=item.chunk.chunk_id,
                title=item.chunk.title,
                version=item.chunk.version,
                heading=item.chunk.heading,
                source_uri=item.chunk.source_uri,
            )
        )
    return citations


def is_grounded(answer: str, chunks: list[RetrievedChunk], min_overlap: float = 0.12) -> bool:
    """Grounding: la respuesta debe apoyarse en el contexto recuperado.

    Si el modelo habla de umbrales que no están en los chunks, se rechaza
    o se pide reformular. En banca una cifra inventada es un incidente.
    """
    if not chunks:
        return False
    answer_tokens = set(tokenize(answer))
    context_tokens = set()
    cited = False
    for item in chunks:
        context_tokens.update(tokenize(item.chunk.text))
        if item.chunk.doc_id.lower() in answer.lower() or item.chunk.chunk_id in answer:
            cited = True
    if not answer_tokens:
        return False
    overlap = len(answer_tokens & context_tokens) / len(answer_tokens)
    return cited and overlap >= min_overlap
