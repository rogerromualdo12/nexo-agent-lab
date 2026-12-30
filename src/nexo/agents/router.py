from nexo.llm.base import LLM
from nexo.prompts import PromptRegistry


def route_query(llm: LLM, prompts: PromptRegistry, query: str, memory: str) -> tuple[str, float]:
    system = prompts.get("router", "v1")
    text, cost = llm.complete(system, f"Memoria:\n{memory}\n\nConsulta:\n{query}")
    route = text.strip().split()[0].lower().strip(".:")
    allowed = {"policy", "product", "fx", "compliance", "ticket", "smalltalk"}
    return (route if route in allowed else "policy"), cost
