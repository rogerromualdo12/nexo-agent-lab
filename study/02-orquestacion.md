# 02 · Orquestación agéntica

El rol pide single-agent, multi-agent, routing, planner/executor, subagentes, máquinas de estado y handoffs. En entrevista te van a pedir **cuándo no** usar multi-agent.

## Single-agent vs multi-agent

**Single-agent.** Un solo loop con tools. Úsalo cuando el dominio es acotado: FAQ de producto + una tool de FX.

**Multi-agent.** Varios especialistas con contratos. Úsalo cuando cambian permisos, vocabularios o dueños: Políticas vs Cumplimiento vs Fraude.

**Caso de uso.** “¿Puedo mandar el DNI por WhatsApp?” es single-agent + RAG. “Investiga AML-1042” es handoff a Cumplimiento.

## Routing

El router elige la ruta **antes** de gastar retrieval o tools caras.

Rutas de Nexo: `policy`, `product`, `fx`, `compliance`, `ticket`, `smalltalk`.

**Ejemplo.** “tipo de cambio del dólar” no debe buscar en políticas de AML.

**Falla típica.** Un router LLM sin fallback. En Nexo, si la ruta no está en el set permitido, cae a `policy`.

## Planner / executor

El planner declara pasos. El executor los corre, mide y puede abortar.

```text
fx -> tool get_fx_rate -> answer
policy -> retrieve -> answer
compliance sin clearance -> handoff
```

Separarlos permite poner `max_iterations` y circuit breakers en el executor sin reescribir el prompt del planner.

## Subagentes

Un subagente tiene una responsabilidad y un skill. En Nexo, el redactor de políticas usa `skills/citar-politicas.md`. Cumplimiento usa `skills/handoff-cumplimiento.md`.

## Máquina de estados

Estados de Nexo: `received → guard_in → load_memory → route → plan → execute → ground → guard_out → persist → done`, con salidas `blocked` y `handoff`.

**Por qué importa.** En un incidente puedes decir exactamente en qué estado se filtró un dato o se abrió el circuit breaker. Un `while True` opaco no se audita.

## Handoffs

Un handoff transfiere la tarea con un sobre: session_id, pregunta ya redactada, rol, motivo. El agente de origen **no improvisa** el contenido restringido.

**Caso de uso.** El analista pide AML-1042. Nexo responde que hizo handoff. No dice “Miraflores”.

**En Nexo.** `plan_for` + `/a2a/handoff`.

## Frameworks del aviso

| Framework | Idea que debes recordar |
| --- | --- |
| LangGraph | Grafo de estados y nodos; bueno para loops con ramas |
| Microsoft Agent Framework | Agentes y workflows en el ecosistema Azure |
| AutoGen | Conversación multiagente |
| CrewAI | Roles y tareas tipo crew |

No memorices APIs. Explica el patrón: estado, mensaje, tool, parada. Luego di con qué framework lo implementarías en Azure.

## Ejercicio

Dibuja el grafo de “contracargo de tarjeta” y el de “caso AML”. Marca dónde hay routing, tool, RAG y handoff. Corre ambos en la consola con rol analista y con cumplimiento.
