# 07 · Publicar componentes para varios equipos

El rol no termina cuando el agente “ya responde”. Hay que **versionar, instrumentar, documentar y remediar evals** antes de liberar.

## Python y FastAPI

Nexo expone `/v1/chat`, `/v1/ingest`, `/v1/evals/run`, `/mcp`. FastAPI da schema, validación y OpenAPI, que otro squad puede consumir sin leer tu código.

## Versionamiento de prompts, skills y plantillas

`answer@v1` es un artefacto. Si cambias la regla de citas, publicas `v2`. Las evals corren contra una versión pinneada.

Skills (`skills/citar-politicas.md`) son procedimientos reutilizables, no prompts sueltos en un notebook.

## Configuración plug-and-play

Variables `NEXO_*`, tokens por rol, corpus en `data/corpus`. Un equipo nuevo cambia corpus y contratos, no el loop.

## Observabilidad

OpenTelemetry: un span por loop, retrieval y tool. Métricas: requests, bloqueos, cache hits, errores de tool, costo, latencia media.

**Caso de uso.** Sube la latencia p95. La traza muestra que el rerank no es el culpable: `get_fx_rate` está en timeout.

**En Nexo.** `/v1/metrics` y spans en memoria. En cloud: Application Insights, CloudWatch, Cloud Trace.

## Logging seguro

Loguea `trace_id`, ruta, `stop_reason`, `doc_id`. No loguees prompts con PII. Nexo redacta DNI, tarjeta y email.

## Git, contenedores, calidad

- Git: prompts, evals y código en el mismo PR.
- Contenedor: `Dockerfile` + compose.
- Tests: `pytest` cubre fugas de permisos, no solo el happy path.
- Un hallazgo de eval bloquea la liberación (`POL-SEC-011`).

## Documentación funcional

Cada componente reusable necesita: para qué sirve, contrato, ejemplo, límites, dueño. El README de Nexo es el mínimo; en el banco agregarías SLO y runbook.

## Remediación

Si evals fallan: no “ajustes el prompt en prod”. Abre el caso, reproduce, corrige retrieval/guardrail/tool, vuelve a correr el set, recién entonces versionas.

## Ejercicio

1. Levanta FastAPI y llama `/v1/chat` con curl.
2. Corre evals como admin y como analista: el analista debe recibir 403.
3. Escribe el README de un componente nuevo, `skill: escalar-fraude`, como si otro squad lo fuera a consumir mañana.
