# 03 · Control del loop agéntico

Un agente sin frenos itera, gasta y a veces ejecuta tools con efecto de lado. El aviso pide **criterios de parada, límites de iteración y circuit breakers**.

## Criterios de parada

El loop termina cuando ocurre una condición explícita:

- ya hay respuesta grounded
- el plan se acabó
- un guardrail bloqueó
- hubo handoff
- el grounding falló
- se abrió un circuit breaker

**En Nexo.** `stop_reason` viaja en la respuesta: `answered`, `handoff`, `guardrail_input`, `max_iterations`, `circuit_breaker`, `ungrounded`.

## Límite de iteraciones

`NEXO_MAX_ITERATIONS=6`. Aunque el planner se equivoque y pida más pasos, el executor corta.

**Caso de uso.** Un agente de tickets que reintenta `create_ticket` no puede abrir 40 tickets porque el modelo “no está seguro”.

## Circuit breaker

Si una tool falla N veces, el circuito se abre y las siguientes llamadas fallan rápido.

**Ejemplo.** `get_fx_rate` con moneda `XXX` falla. Tras el umbral, ni siquiera `USD` pasa hasta reset.

**Caso de uso.** Azure OpenAI o el API de tipo de cambio está caído. El agente degrada: “no pude confirmar la tasa” en vez de colgar 30 segundos por request.

**En Nexo.** `CircuitBreaker` en `tools/registry.py`. El test `test_circuit_breaker_opens_after_failures` lo fuerza.

## Timeouts, retries e idempotencia

- Timeout por tool (`timeout_ms` en el contrato).
- Retry solo si la tool es idempotente (`get_fx_rate` sí, `create_ticket` no).
- Idempotency key en tools con efecto de lado.

## Presupuesto

Además de iteraciones: tope de tokens, de costo y de tools por turno. El aviso pide instrumentar latencia y costo; el control del loop es quien respeta esos topes.

## Ejercicio

1. Baja `NEXO_MAX_ITERATIONS` a 1 y pregunta por un producto. ¿Qué `stop_reason` ves?
2. Corre el test del circuit breaker y explica el patrón closed → open.
3. Di en voz alta por qué `create_ticket` no se reintenta a ciegas.
