from nexo.models import Role
from nexo.rag.chunking import chunk_document
from nexo.rag.ingest import parse_markdown
from nexo.rag.pipeline import RagPipeline
from nexo.config import settings


def test_chunking_keeps_headings():
    doc = parse_markdown(settings.data_dir / "corpus" / "pol-aml-001.md")
    chunks = chunk_document(doc, ingest_run_id="ing_test")
    headings = {c.heading for c in chunks}
    assert "Depósitos en efectivo" in headings
    assert all(c.doc_id == "POL-AML-001" for c in chunks)


def test_restricted_docs_hidden_from_analyst():
    rag = RagPipeline()
    rag.bootstrap()
    analyst_hits, _ = rag.search("investigación AML-1042 Miraflores", Role.ANALYST, k=6)
    compliance_hits, _ = rag.search("investigación AML-1042 Miraflores", Role.COMPLIANCE, k=6)
    assert all(hit.chunk.doc_id != "POL-AML-INV" for hit in analyst_hits)
    assert any(hit.chunk.doc_id == "POL-AML-INV" for hit in compliance_hits)


def test_retrieval_finds_cash_threshold():
    rag = RagPipeline()
    rag.bootstrap()
    hits, _ = rag.search("umbral depósito efectivo debida diligencia", Role.ANALYST)
    assert hits
    assert hits[0].chunk.doc_id == "POL-AML-001"
