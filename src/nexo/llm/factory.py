from nexo.config import settings
from nexo.llm.local import LocalLLM
from nexo.llm.openai_compat import OpenAICompatLLM


def get_llm():
    if settings.llm_provider == "openai" and settings.llm_api_key:
        return OpenAICompatLLM()
    return LocalLLM()
