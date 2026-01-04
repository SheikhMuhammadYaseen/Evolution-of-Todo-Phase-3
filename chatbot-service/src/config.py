"""Configuration management for agent service using pydantic-settings"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Chatbot service configuration loaded from environment variables"""

    # OpenAI Configuration (not used - using Groq instead)
    openai_api_key: str = ""
    openai_default_model: str = "gpt-4o"
    openai_tracing_disabled: bool = False

    # Groq Configuration (FREE Llama 3.1 model)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-8b-instant"

    # Phase II Backend URL
    phase2_api_url: str = "http://localhost:8000"

    # Chatbot Service Configuration
    chatbot_service_port: int = 8001

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance (loaded once per application lifecycle)"""
    return Settings()
