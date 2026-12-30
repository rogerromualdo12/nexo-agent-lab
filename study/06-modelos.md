# 06 · Modelos, cloud, adaptación y serving

El aviso pide integrar y optimizar modelos en cloud de IA generativa y open source, y aplicar fine-tuning, LoRA o cuantización **cuando el caso lo requiera**. La frase clave es la última: no todo se fine-tunea.

## Cloud del aviso

| Servicio | Para qué lo nombrarías |
| --- | --- |
| Azure OpenAI Service | LLM y embeddings managed, red privada, PTU |
| Azure AI Search | Índice híbrido, filtros, semantic ranker |
| AWS Bedrock | Varios modelos con una API, guardrails |
| GCP Vertex AI | Gemini, endpoints, evals |

Nexo abstrae el LLM detrás de `complete()`. El default es local. `NEXO_LLM_PROVIDER=openai` apunta a OpenAI, Azure OpenAI o vLLM.

## Evaluación técnica entre modelos

Antes de casarte con un modelo: calidad en tu set dorado, latencia p95, costo por 1k turnos, ventana de contexto, tool-calling, residencia de datos, cuotas.

**Caso de uso.** Un router puede vivir en un modelo chico y barato. El redactor de dictámenes, en uno más fuerte. Eso es routing de modelos, no solo de intents.

## Open source, Hugging Face, vLLM, TGI

- Hugging Face: pesos, tokenizers, datasets.
- vLLM: serving de alto throughput con PagedAttention.
- TGI: serving de Hugging Face.

Los usarías si hay requisito de residencia, costo a escala o un modelo fine-tuneado propio. En banca, el costo de operar GPU y el parcheo de seguridad entran en la decisión.

## Fine-tuning vs RAG vs prompt

| Necesidad | Primera opción |
| --- | --- |
| Conocimiento que cambia (políticas) | RAG |
| Formato, tono, taxonomía estable | Prompt + evals, luego SFT |
| Estilo o dominio con poco dato | LoRA |
| Latencia/costo de inferencia | Cuantización, batching, modelo más chico |

## LoRA

Low-Rank Adaptation: congelas `W` y aprendes un parche `BA` de rango bajo.

`W' = W + (alpha/r) BA`

**En Nexo.** `python labs/lora_toy.py`

**Caso de uso.** El modelo base ya entiende español. Quieres el estilo de notas de cumplimiento. LoRA sobre un set curado, no sobre PDFs crudos.

## Cuantización

Pasar pesos o embeddings a int8/int4. Menos memoria, más throughput, algo de error.

**En Nexo.** `python labs/quantization_toy.py` mide MAE de un vector.

**Cuidado.** Mide calidad en el set dorado después de cuantizar. Un ahorro de GPU que baja grounding no se publica.

## GPUs

Entrenamiento: VRAM para pesos, gradientes y optimizer. Inferencia: batch, KV cache, cuantización. No hace falta recitar kernels; sí saber por qué un 70B en fp16 no entra en una GPU de 24 GB y qué palancas tienes.

## Ejercicio

1. Corre los dos labs y explica LoRA y cuantización en 60 segundos cada uno.
2. Diseña una comparativa Azure OpenAI vs modelo open source en vLLM para el redactor de Nexo: datos, métricas, riesgos.
3. Di un caso donde **no** harías fine-tuning.
