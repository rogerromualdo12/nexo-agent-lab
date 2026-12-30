# 08 · Entrevista, banca y deseables

## Cómo contar tu experiencia

Estructura de 2 minutos:

1. Problema de negocio y riesgo (dato, permiso, costo).
2. Andamiaje: contexto, tools, loop, memoria, guardrails, evals.
3. Decisión de orquestación: single vs multi, por qué.
4. Cómo mediste y qué no publicaste.
5. Qué reutilizaría otro equipo.

Usa Nexo como demo: cambia de analista a cumplimiento y muestra el handoff.

## Preguntas que conviene ensayar

1. ¿Dónde pones el filtro de permisos en un RAG?
2. ¿Cuándo un multi-agent es peor que un single-agent?
3. ¿Cómo evitas que el loop abra tickets en cadena?
4. ¿Qué métricas miras antes de liberar un componente?
5. ¿RAG, fine-tuning o LoRA para políticas que cambian cada mes?
6. ¿MCP o A2A para conectar el agente de canales con Cumplimiento?
7. ¿Cómo versionas un prompt que ya usan cuatro squads?
8. ¿Qué haces si el retriever trae el chunk correcto y el modelo igual inventa el umbral?

## Banca y entornos regulados

- Trazabilidad de ingesta y de respuesta.
- Minimización de PII.
- Separación de funciones: canales no ven investigaciones.
- Human-in-the-loop en ROS, crédito y fraude.
- Residencia de datos y redes privadas (Azure OpenAI + VNet).
- El agente recomienda; no aprueba excepciones de política.

## Deseables del aviso

- **SDKs internos:** Nexo es un mini SDK: contratos, roles, evals, docs.
- **Frameworks:** explica patrones; nombra LangGraph o Microsoft Agent Framework como implementación.
- **Azure AI Engineer Associate:** cubre Azure OpenAI, AI Search, responsible AI. Vale repasarlo si vas a un shop Microsoft.
- **Java / .NET:** el banco puede tener cores en esos lenguajes. Tu FastAPI puede convivir detrás de un API gateway; no necesitas reescribir el loop.
- **Inglés:** lee la doc de MCP, A2A, Azure OpenAI y OpenTelemetry en inglés. En entrevista puedes responder en español y citar el término original.

## Simulacro

Pide a alguien (o a Cursor) que te entreviste 25 minutos con el aviso en la mano. Cierra abriendo Nexo y resolviendo en vivo:

- umbral de efectivo
- fuga AML como analista
- evals en rojo si quitas las citas

## Checklist final

- [ ] Dibujo el loop y sus estados
- [ ] Explico RAG de punta a punta con un fallo de grounding
- [ ] Distingo memoria, cache e índice
- [ ] Muestro un contrato de tool y un permiso denegado
- [ ] Cuento un circuit breaker con un caso de API caída
- [ ] Elijo cloud vs open source con criterios, no con moda
- [ ] Sé cuándo LoRA o cuantización sí aplican
- [ ] Tengo un repo que un entrevistador puede correr
