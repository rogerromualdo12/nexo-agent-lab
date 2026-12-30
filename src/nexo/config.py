from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NEXO_", env_file=".env", extra="ignore")

    llm_provider: str = "local"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_api_version: str = ""
    max_iterations: int = 6
    circuit_failures: int = 3
    cache_ttl_seconds: int = 120
    data_dir: Path = ROOT / "data"
    prompts_dir: Path = ROOT / "prompts"
    store_dir: Path = ROOT / ".nexo"


settings = Settings()
