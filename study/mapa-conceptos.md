# Mapa de conceptos del aviso

Fuente: [AI Engineer - Expert · KSR Global](https://ksr-global.viterbit.site/ai-engineer-expert-whSoUnlCjd_L/)

| Concepto | Módulo | Ejemplo corto | Caso Banco Andino | Código |
| --- | --- | --- | --- | --- |
| Contexto | 01 | “¿y el umbral?” necesita historial | Plantilla común para squads | `prompts/answer/v1.md` |
| Tools | 01, 05 | `get_fx_rate` | Mesa FX | `src/nexo/tools/` |
| Loop agéntico | 01, 03 | retrieve → answer | Originación no aprueba sola | `orchestrator.py` |
| Memoria corta | 01 | follow-up de la sesión | Analista sigue el mismo caso | `memory/short_term.py` |
| Memoria larga | 01 | último tema = políticas | Personalizar sin PII | `memory/long_term.py` |
| Cache | 01, 04 | misma query + rol + índice | Bajar latencia de RAG | `memory/cache.py` |
| Guardrails | 01 | bloquear inyección | DNI pegado en el chat | `guardrails/engine.py` |
| Evaluaciones | 01, 07 | set dorado | No liberar si hay fuga | `evals/runner.py` |
| Single-agent | 02 | FAQ + una tool | Tipo de cambio | `planner.py` |
| Multi-agent | 02 | policy vs compliance | Canales ≠ investigación | `specialists.py` |
| Routing | 02 | fx vs policy | No buscar AML para un FX | `router.py` |
| Planner/executor | 02 | plan de 2-3 pasos | Separar decisión y ejecución | `planner.py` |
| Subagentes | 02 | redactor de políticas | Skill de citas | `skills/` |
| Máquina de estados | 02 | `guard_in` → `route` | Auditoría de incidentes | `agents/state.py` |
| Handoffs | 02, 05 | analista → cumplimiento | AML-1042 | `a2a/cards.py` |
| Criterios de parada | 03 | `stop_reason` | Cerrar el turno | `orchestrator.py` |
| Límite de iteraciones | 03 | max 6 | Evitar loops caros | `config.py` |
| Circuit breaker | 03 | tool caída | API FX timeout | `tools/registry.py` |
| Chunking | 04 | por encabezado + overlap | No mezclar umbral y ROS | `rag/chunking.py` |
| Embeddings | 04 | vector de la query | Mismo modelo docs/query | `rag/textutil.py` |
| Indexación vectorial | 04 | upsert + metadata | Azure AI Search / Qdrant | `rag/store.py` |
| Recuperación | 04 | híbrido RRF | “ROS” vs “depósito raro” | `rag/retrieve.py` |
| Re-ranking | 04 | 8 → 4 | Semantic ranker | `rag/rerank.py` |
| Grounding | 04 | cita + overlap | No inventar 10,000 | `rag/ground.py` |
| Ingesta trazable | 04 | run_id + hash | Auditoría del martes | `rag/ingest.py` |
| Auth y permisos | 05 | Bearer + rol | Entra ID en prod | `auth.py` |
| Contratos | 05 | JSON Schema | SDK interno | `tools/contracts.py` |
| MCP | 05 | tools/list | Cursor u otro host | `mcp/server.py` |
| A2A | 05 | agent card | Handoff entre squads | `a2a/cards.py` |
| Azure OpenAI / Search | 06 | managed LLM + índice | Shop Microsoft | `.env.example` |
| Bedrock / Vertex | 06 | multi-modelo | Multi-cloud | módulo 06 |
| Fine-tuning | 06 | SFT de formato | Dictámenes estables | módulo 06 |
| LoRA | 06 | parche de bajo rango | Estilo de cumplimiento | `labs/lora_toy.py` |
| Cuantización | 06 | int8 | Bajar VRAM | `labs/quantization_toy.py` |
| vLLM / TGI | 06 | serving open source | Residencia de datos | módulo 06 |
| GPUs | 06 | VRAM y batch | Inferencia optimizada | módulo 06 |
| FastAPI | 07 | `/v1/chat` | Consumo multi-equipo | `api/app.py` |
| Prompts versionados | 07 | `answer@v1` | No romper squads | `prompts/` |
| OpenTelemetry | 07 | span por tool | p95 y costo | `observability/` |
| Git y contenedores | 07 | pytest + Docker | Liberar con evidencia | `Dockerfile` |
| Banca / regulado | 08 | human-in-the-loop | ROS y crédito | corpus |
| Frameworks | 02, 08 | LangGraph, MAF, CrewAI, AutoGen | Implementación | módulo 02 |
