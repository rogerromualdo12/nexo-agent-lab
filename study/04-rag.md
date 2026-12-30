# 04 · RAG avanzado e ingesta con trazabilidad

RAG no es “pegar PDFs al prompt”. El aviso enumera la cadena completa: **chunking, embeddings, indexación vectorial, recuperación, re-ranking y grounding**, más ingesta trazable.

## Ingesta

Cada documento entra con `doc_id`, versión, clasificación, `source_uri` y hash. Cada corrida deja `run_id`.

**Caso de uso.** Auditoría pregunta qué versión de `POL-AML-001` estaba indexada el martes. `/v1/lineage` responde.

**En Nexo.** `ingest_corpus`.

## Chunking

Nexo parte por encabezados y luego por ventana con overlap.

**Por qué.** “Depósitos en efectivo” y “ROS” son secciones distintas. Un chunk que las mezcla hace que el agente cite umbrales junto a notas de investigación.

**Tradeoff.** Chunks chicos: más precisión, menos contexto. Chunks grandes: más contexto, más ruido. El overlap evita cortar una frase a la mitad.

## Embeddings

Un embedding es un vector que acerca textos parecidos. Nexo usa hashing local para estudiar el contrato sin GPU. En producción: `text-embedding-3-large`, Azure OpenAI embeddings, o un modelo open source.

**No olvides.** El mismo modelo embebe documentos y queries. Si cambias de modelo, reindexas.

## Indexación vectorial

El índice guarda vector + metadata. El filtro de permisos va **antes** del ranking.

Vector stores del aviso: Azure AI Search, Cosmos DB, PostgreSQL/pgvector, Pinecone, Qdrant. El orquestador solo necesita `upsert` y `search`.

## Recuperación

Nexo hace híbrido: similitud vectorial + BM25, fusionados con Reciprocal Rank Fusion.

**Ejemplo.** “ROS” es acrónimo exacto: gana el léxico. “avisar por un depósito raro”: gana el semántico.

## Re-ranking

El retriever trae 8 candidatos baratos. El reranker reordena y deja 4. En producción: cross-encoder, Cohere Rerank o semantic ranker de Azure AI Search.

## Grounding

La respuesta debe apoyarse en chunks y citar `doc_id` + versión. Si no hay evidencia, se dice. Una cifra inventada en banca es un incidente.

**En Nexo.** `is_grounded` exige cita y overlap con el contexto.

## Permisos

`POL-AML-INV` es `restricted`. El analista no lo recupera, aunque el score sea alto. El asesor solo ve `public`.

## Ejercicio

1. Pregunta el umbral de efectivo y verifica la cita.
2. Busca `AML-1042 Miraflores` como analista y como cumplimiento (`tests/test_rag.py`).
3. Cambia un documento, reindexa como admin y mira cómo cambia `index_version`.
4. Explica cuándo usarías Azure AI Search vs pgvector vs Qdrant.
