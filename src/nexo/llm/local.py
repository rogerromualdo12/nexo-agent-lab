from __future__ import annotations

import re


class LocalLLM:
    """Modelo local determinístico para estudiar el loop sin API key.

    No intenta ser un LLM real. Implementa el mismo contrato `complete`
    para que el orquestador, los prompts y las evals no cambien cuando
    conectas Azure OpenAI, Bedrock o un modelo servido con vLLM.
    """

    name = "local-deterministic"

    def complete(self, system: str, user: str) -> tuple[str, float]:
        blob = f"{system}\n{user}".lower()
        if "clasifica la consulta" in blob or "eres el router" in blob:
            return self._route(user), 0.0
        if "eres el planner" in blob:
            return "plan-local", 0.0
        return self._answer(user), 0.0

    def _route(self, user: str) -> str:
        text = user.lower()
        rules = [
            ("compliance", ["aml-", "ros", "investigacion", "investigación", "caso aml"]),
            ("fx", ["tipo de cambio", "dólar", "dolar", "usd", "euro", "fx"]),
            ("ticket", ["ticket", "incidente", "abrir un caso"]),
            ("product", ["producto", "tarjeta", "cuenta ahorro", "crédito pyme", "credito pyme", "cta-"]),
            ("policy", ["política", "politica", "puedo", "debo", "umbral", "depósito", "deposito", "dni", "lavado", "privacidad", "procedimiento", "norma"]),
        ]
        for route, keys in rules:
            if any(key in text for key in keys):
                return route
        return "smalltalk"

    def _answer(self, user: str) -> str:
        # El orquestador ya arma la respuesta grounded; este fallback cubre smalltalk.
        if re.search(r"hola|buenos|hey", user.lower()):
            return "Hola. Soy Nexo, el andamiaje interno de Banco Andino. Puedo consultar políticas, productos y tipo de cambio."
        return "Puedo ayudarte con políticas internas, fichas de producto o tipo de cambio. ¿Qué necesitas revisar?"
