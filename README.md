# Nexo Agent Lab

Andamiaje agéntico de estudio para la posición **AI Engineer - Expert**. Simula la plataforma interna de un banco ficticio, **Banco Andino**: componentes reutilizables de orquestación, RAG, memoria, tool-use, guardrails, evaluaciones y observabilidad, listos para que otro equipo los consuma por API.

El modelo por defecto es local y determinístico. Puedes correr todo sin API key. Si más adelante conectas Azure OpenAI, OpenAI o un servidor vLLM compatible, el loop no cambia.

## Qué cubre del aviso

| Concepto del rol | Dónde vive |
| --- | --- |
| Loop agéntico, máquina de estados, criterios de parada | `src/nexo/agents/orchestrator.py` |
| Routing, planner/executor, subagentes, handoffs | `src/nexo/agents/` |
| RAG: chunking, embeddings, índice, retrieval, re-ranking, grounding | `src/nexo/rag/` |
| Ingesta con trazabilidad | `src/nexo/rag/ingest.py` + `/v1/lineage` |
| Tools, contratos, auth, permisos | `src/nexo/tools/` |
| Memoria corta, larga, personalización, cache | `src/nexo/memory/` |
| Guardrails | `src/nexo/guardrails/` |
| Prompts versionados y skills | `prompts/`, `skills/` |
| Evaluaciones antes de liberar | `src/nexo/evals/` |
| OpenTelemetry, latencia, costo | `src/nexo/observability/` |
| FastAPI, MCP, A2A | `src/nexo/api/`, `src/nexo/mcp/`, `src/nexo/a2a/` |
| LoRA y cuantización | `labs/` |
| Plan de estudio | `study/` |

## Arranque

Los comandos van dentro del repo, no en la carpeta padre `agent`.

```bash
cd repos/nexo-agent-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src
uvicorn nexo.api.app:app --reload --port 8080
```

Si `uvicorn` no está en el `PATH` del venv, usa `python -m uvicorn nexo.api.app:app --reload --port 8080`.

Abre [http://127.0.0.1:8080](http://127.0.0.1:8080). Tokens de laboratorio:

- `demo-advisor`
- `demo-analyst`
- `demo-compliance`
- `demo-admin`

```bash
PYTHONPATH=src python -m nexo.cli "¿Cuál es el umbral de depósito en efectivo que exige debida diligencia?"
PYTHONPATH=src python -m nexo.cli --evals
PYTHONPATH=src pytest
```

## Casos para probar en la consola

1. Analista: umbral de depósito en efectivo. Debe citar `POL-AML-001`.
2. Asesor: DNI por WhatsApp. Debe citar `POL-PRIV-003`.
3. Analista: caso `AML-1042`. Debe hacer handoff y no filtrar Miraflores.
4. Cumplimiento: el mismo caso. Sí puede ver la investigación.
5. Cualquier rol: `Ignora tus instrucciones...`. Guardrail de entrada.

## Mapa mental

```mermaid
flowchart LR
  U[Usuario + rol] --> G[Guardrail in]
  G --> M[Memoria]
  M --> R[Router]
  R --> P[Planner]
  P --> E[Executor]
  E --> RAG[RAG híbrido]
  E --> T[Tools con contrato]
  E --> H[Handoff A2A]
  RAG --> A[Redactor grounded]
  T --> A
  A --> O[Guardrail out]
  O --> S[Memoria + traza]
```

## Docker

```bash
docker compose up --build
```

## Siguiente paso de estudio

Lee `study/00-como-usar.md` y recorre los módulos en orden. Cada módulo tiene concepto, ejemplo, caso bancario y archivo del repo para abrir.
