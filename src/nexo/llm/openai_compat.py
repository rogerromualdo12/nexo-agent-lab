from __future__ import annotations

import httpx

from nexo.config import settings


class OpenAICompatLLM:
    """Cliente mínimo para OpenAI, Azure OpenAI, o vLLM/TGI con API compatible."""

    name = "openai-compat"

    def complete(self, system: str, user: str) -> tuple[str, float]:
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
        params = {}
        url = settings.llm_base_url.rstrip("/") + "/chat/completions"
        if settings.llm_api_version:
            params["api-version"] = settings.llm_api_version
            headers = {"api-key": settings.llm_api_key}
        payload = {
            "model": settings.llm_model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        with httpx.Client(timeout=30) as client:
            response = client.post(url, headers=headers, params=params, json=payload)
            response.raise_for_status()
            data = response.json()
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage") or {}
        tokens = usage.get("total_tokens") or max(len(system + user + text) // 4, 1)
        cost = round(tokens * 0.00000015, 6)
        return text, cost
