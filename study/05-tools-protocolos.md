# 05 · Tool-use, APIs corporativas, MCP y A2A

El agente no “entra a los sistemas”. Llama tools con autenticación, permisos y contrato.

## Integración de APIs

Patrón:

1. El planner elige una tool, no una URL.
2. El registro valida rol y schema.
3. El adaptador llama el API corporativo (FX, core, tickets).
4. La respuesta vuelve tipada al loop.

**Caso de uso.** Tipo de cambio: API de mesa FX. El canal nunca ve credenciales del API.

## Autenticación y permisos

Nexo usa Bearer de laboratorio mapeado a rol. En el banco real: Entra ID, managed identity, RBAC.

Capas:

- ¿Quién es el usuario?
- ¿Qué tools puede invocar?
- ¿Qué documentos puede recuperar?
- ¿Qué puede escribir (`create_ticket`)?

**Falla típica.** Filtrar documentos solo en el prompt: “no muestres restringidos”. El retrieval ya los trajo y pueden quedar en logs.

## Contratos de servicio

Cada tool publica JSON Schema, timeout, idempotencia y si tiene efecto de lado. Eso es lo que consume otro equipo, igual que un SDK interno.

## MCP

Model Context Protocol estandariza cómo un host (Cursor, un agente, un IDE) descubre y llama tools: `tools/list`, `tools/call`.

**En Nexo.** `POST /mcp`. El asesor no ve `lookup_case`; cumplimiento sí.

**Para la entrevista.** MCP es el enchufe de tools. No reemplaza auth ni evals.

## A2A

Agent-to-Agent: un agente publica una tarjeta de capacidades y otro le manda una tarea. El handoff de cumplimiento en Nexo usa ese sobre (`/a2a/agents`, `/a2a/handoff`).

**MCP vs A2A.** MCP conecta un modelo con tools y contexto. A2A conecta agentes entre sí.

## Ejercicio

1. Lista tools por MCP con `demo-advisor` y `demo-compliance`.
2. Intenta `lookup_case` como analista.
3. Explica cómo versionarías `create_ticket` v1 → v2 sin romper al squad de operaciones.
