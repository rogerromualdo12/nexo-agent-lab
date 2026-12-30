"""A2A (Agent-to-Agent): cada subagente publica una tarjeta con capacidades.

El orquestador no importa la implementación del otro agente: lee la tarjeta,
manda una tarea y recibe un resultado. El handoff de cumplimiento usa este
sobre, no un llamado interno opaco.
"""

AGENT_CARDS = {
    "policy": {
        "name": "policy",
        "description": "Responde con políticas visibles y citas.",
        "skills": ["citar-politicas"],
    },
    "compliance": {
        "name": "compliance",
        "description": "Atiende casos restringidos y ROS.",
        "skills": ["handoff-cumplimiento"],
    },
    "product": {
        "name": "product",
        "description": "Fichas de producto según rol.",
        "skills": [],
    },
}


def handoff_envelope(session_id: str, target: str, reason: str, question: str) -> dict:
    card = AGENT_CARDS[target]
    return {
        "protocol": "a2a-lab",
        "session_id": session_id,
        "to": card,
        "reason": reason,
        "question": question,
    }
