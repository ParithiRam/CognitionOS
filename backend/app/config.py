from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "CognitionOS"
    app_version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"

    # NVIDIA Build API (OpenAI-compatible)
    nvidia_api_key: Optional[str] = None
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_model_small: str = "meta/llama-3.1-8b-instruct"
    nvidia_model_large: str = "meta/llama-3.1-70b-instruct"

    # Graph configuration
    graph_embedding_dim: int = 1536
    max_trace_depth: int = 50
    event_retention_days: int = 90

    # Cognee configuration (uses NVIDIA via OpenAI-compatible endpoint)
    cognee_llm_provider: str = "openai"
    cognee_llm_model: str = "meta/llama-3.1-8b-instruct"
    cognee_embedding_provider: str = "fastembed"
    cognee_embedding_model: str = "BAAI/bge-small-en-v1.5"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
