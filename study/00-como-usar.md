# Cómo usar este plan

Este plan existe para **recordar y poder explicar** cada concepto del aviso [AI Engineer - Expert](https://ksr-global.viterbit.site/ai-engineer-expert-whSoUnlCjd_L/). No es un curso genérico de “aprende IA”. Cada módulo cierra con un caso de Banco Andino y un archivo de Nexo que puedes correr.

## Método de cada sesión

1. Lee el concepto en voz alta, como si se lo explicaras a un equipo consumidor.
2. Corre el ejemplo en Nexo.
3. Cambia una variable: rol, pregunta, umbral, tool caída.
4. Escribe 5 líneas: qué pasó, por qué, qué fallaría en producción.

## Orden recomendado

| Módulo | Tema | Por qué va aquí |
| --- | --- | --- |
| 01 | Andamiaje: contexto, tools, loop, memoria, guardrails, evals | Es el vocabulario del rol |
| 02 | Orquestación | El aviso pide ser referente de orquestación |
| 03 | Control del loop | Evita agentes infinitos o caros |
| 04 | RAG e ingesta | El bloque más preguntado en entrevistas |
| 05 | Tools, APIs, MCP, A2A | Integración corporativa |
| 06 | Modelos, cloud, LoRA, cuantización | Elegir y optimizar |
| 07 | Producción: FastAPI, OTel, prompts, Git, contenedores | Publicar para varios equipos |
| 08 | Entrevista y deseables | Banca, SDKs, Azure, frameworks |

## Ritmo

Si ya construiste agentes, usa los módulos como checklist de entrevista: 1 módulo por sesión, más un simulacro del módulo 08. Si algún tema está oxidado, implementa el ejercicio del módulo en Nexo antes de pasar al siguiente.

## Señal de que ya lo recuerdas

Puedes dibujar el loop en una pizarra, decir dónde se corta una fuga de permisos, y explicar por qué un RAG sin grounding ni evals no se publica a otros equipos.
