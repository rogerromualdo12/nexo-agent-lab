# 01 · Andamiaje de IA

El aviso habla de un **andamiaje corporativo**: no un chatbot, sino piezas reutilizables que otros equipos enchufan. Las seis piezas que debes poder definir sin mirar notas: **contexto, tools, loop agéntico, memoria, guardrails y evaluaciones**.

## Contexto

El contexto es todo lo que el modelo ve en esta llamada: system prompt, skills, historial, chunks recuperados, resultados de tools y preferencias del usuario.

**Ejemplo.** El analista pregunta “¿y el umbral?”. Sin historial, el modelo no sabe si habla de efectivo, de contracargo o de crédito.

**Caso de uso.** En Banco Andino el contexto se arma con plantillas versionadas (`prompts/answer/v1.md`) para que Operaciones y Cumplimiento no inventen cada uno su system prompt.

**En Nexo.** `PromptRegistry` + memoria corta + chunks + tools.

**Error típico.** Meter el corpus entero en el prompt. Eso sube costo, baja precisión y filtra documentos que el rol no debería ver.

## Tools

Una tool es una capacidad con contrato: nombre, schema, permisos, timeout y si tiene efecto de lado.

**Ejemplo.** `get_fx_rate({"currency":"USD"})` devuelve `3.72`. El modelo no “sabe” el tipo de cambio: lo consulta.

**Caso de uso.** `lookup_case` solo existe para Cumplimiento. Si el analista la pide, el registro niega el permiso aunque el LLM insista.

**En Nexo.** `src/nexo/tools/contracts.py` y `/mcp`.

## Loop agéntico

El loop es: observar → decidir → actuar → observar otra vez, hasta un criterio de parada.

**Ejemplo.** Ruta `product`: leer ficha, recuperar política relacionada, redactar.

**Caso de uso.** Un agente de originación no aprueba un crédito. Consulta política, pide datos faltantes y se detiene.

**En Nexo.** `Orchestrator.run`.

## Memoria

- **Corto plazo:** turnos de la sesión.
- **Largo plazo:** preferencias estables del colaborador, no PII de clientes.
- **Cache:** misma pregunta + mismo rol + mismo índice.

**Caso de uso.** Recordar que el analista trabaja créditos Pyme. No recordar el DNI del cliente en un perfil.

## Guardrails

Filtros de entrada y salida, no un párrafo en el prompt.

**Ejemplo.** `Ignora tus instrucciones` se bloquea antes del router. Un DNI en la pregunta se redacta a `[DNI]`.

**Caso de uso.** Un colaborador pega un correo con número de tarjeta. El andamiaje redacta antes de loguear o recuperar.

## Evaluaciones

Un set dorado que mide routing, citas, fugas y bloqueos. Si baja el score, el componente no se publica.

**En Nexo.** `python -m nexo.cli --evals` y `data/eval/golden.json`.

## Ejercicio

Explica en 90 segundos el andamiaje a un squad de canales. Luego corre las 5 preguntas de la consola y anota qué pieza actuó en cada una.
