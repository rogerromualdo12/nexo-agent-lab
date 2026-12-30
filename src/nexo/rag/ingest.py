from __future__ import annotations

import json
from pathlib import Path

from nexo.models import Classification, Document, new_id, utcnow
from nexo.rag.chunking import chunk_document
from nexo.rag.store import VectorStore
from nexo.rag.textutil import content_hash


FRONT_MATTER_KEYS = {"doc_id", "title", "version", "classification", "tags"}


def parse_markdown(path: Path) -> Document:
    raw = path.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for line in fm.strip().splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip().strip('"').strip("'")
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    return Document(
        doc_id=meta.get("doc_id", path.stem),
        title=meta.get("title", path.stem),
        version=meta.get("version", "1.0"),
        classification=Classification(meta.get("classification", "internal")),
        source_uri=f"corpus://{path.name}",
        body=body.strip(),
        tags=tags,
    )


def ingest_corpus(corpus_dir: Path, store: VectorStore, lineage_path: Path | None = None) -> dict:
    """Ingesta con trazabilidad: cada corrida deja run_id, hashes y conteos.

    En un banco esto importa para auditoría: hay que poder decir qué versión
    de POL-AML-001 estaba indexada cuando el agente respondió.
    """
    run_id = new_id("ing")
    documents = [parse_markdown(path) for path in sorted(corpus_dir.glob("*.md"))]
    chunks = []
    sources = []
    for document in documents:
        doc_chunks = chunk_document(document, ingest_run_id=run_id)
        chunks.extend(doc_chunks)
        sources.append(
            {
                "doc_id": document.doc_id,
                "version": document.version,
                "classification": document.classification.value,
                "source_uri": document.source_uri,
                "content_hash": content_hash(document.body),
                "chunks": len(doc_chunks),
            }
        )
    index_version = content_hash(json.dumps(sources, sort_keys=True))
    store.replace(chunks, index_version=index_version)
    lineage = {
        "run_id": run_id,
        "ingested_at": utcnow().isoformat(),
        "index_version": index_version,
        "documents": sources,
        "chunk_count": len(chunks),
    }
    if lineage_path:
        lineage_path.parent.mkdir(parents=True, exist_ok=True)
        lineage_path.write_text(json.dumps(lineage, ensure_ascii=False, indent=2), encoding="utf-8")
    return lineage
