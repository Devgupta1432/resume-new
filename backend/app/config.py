"""Configuration and environment settings."""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""
    
    # LLM Configuration
    llm_provider: str = os.getenv("LLM_PROVIDER", "openai_compatible")
    openai_base_url: str = os.getenv(
        "OPENAI_BASE_URL", 
        "https://openai.generative.engine.capgemini.com/v1"
    )
    openai_model: str = os.getenv("OPENAI_MODEL", "claude-sonnet-4-5-20250929")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Server Configuration
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    debug: bool = True
    
    # Memory Configuration
    max_short_term_memory: int = 100
    max_episodic_memory: int = 1000
    max_semantic_memory: int = 500
    max_taxonomic_memory: int = 300
    max_procedural_memory: int = 200
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
