from __future__ import annotations

import re

from nexo.models import Chunk, Document
from nexo.rag.textutil import content_hash

HEADING_RE = re.compile(r"^#{1,3} (.+)$", re.MULTILINE)


def chunk_document(
    document: Document,
    ingest_run_id: str,
    max_chars: int = 520,
    overlap: int = 80,
) -> list[Chunk]:
    """Chunking estructural: respeta encabezados y aplica overlap.

    Caso de uso bancario: una política de AML tiene secciones (debida
    diligencia, ROS, umbrales). Cortar a mitad de sección degrada el
    grounding y hace que el agente cite un párrafo incompleto.
    """
    sections = _split_sections(document.body)
    chunks: list[Chunk] = []
    ordinal = 0
    for heading, text in sections:
        for piece in _window(text, max_chars=max_chars, overlap=overlap):
            chunks.append(
                Chunk(
                    chunk_id=f"{document.doc_id}:{document.version}:{ordinal}",
                    doc_id=document.doc_id,
                    title=document.title,
                    version=document.version,
                    classification=document.classification,
                    source_uri=document.source_uri,
                    heading=heading,
                    text=piece.strip(),
                    ordinal=ordinal,
                    ingest_run_id=ingest_run_id,
                    content_hash=content_hash(piece),
                )
            )
            ordinal += 1
    return chunks


def _split_sections(body: str) -> list[tuple[str, str]]:
    matches = list(HEADING_RE.finditer(body))
    if not matches:
        return [("cuerpo", body.strip())]
    sections: list[tuple[str, str]] = []
    if matches[0].start() > 0:
        preamble = body[: matches[0].start()].strip()
        if preamble:
            sections.append(("intro", preamble))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        heading = match.group(1).strip()
        text = body[match.end() : end].strip()
        if text:
            sections.append((heading, text))
    return sections


def _window(text: str, max_chars: int, overlap: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    pieces = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        pieces.append(text[start:end])
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return pieces
