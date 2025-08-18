"""
LLM Provider factory — creates the configured provider based on environment settings.
"""
import structlog
from app.config import get_settings
from app.services.ai import BaseLLMProvider, LLMProviderType
from app.services.ai.openai_provider import OpenAIProvider
from app.services.ai.anthropic_provider import AnthropicProvider
from app.services.ai.openrouter_provider import OpenRouterProvider
from app.services.ai.local_provider import LocalLLMProvider

logger = structlog.get_logger(__name__)
settings = get_settings()

_provider_instance: BaseLLMProvider | None = None

def get_llm_provider() -> BaseLLMProvider:
    """Get the configured LLM provider (singleton)."""
    global _provider_instance
    if _provider_instance is not None:
        return _provider_instance
    provider_type = settings.LLM_PROVIDER
    if provider_type == "openai":
        _provider_instance = OpenAIProvider()
    elif provider_type == "anthropic":
        _provider_instance = AnthropicProvider()
    elif provider_type == "openrouter":
        _provider_instance = OpenRouterProvider()
    elif provider_type == "local":
        _provider_instance = LocalLLMProvider()
    else:
        raise ValueError(f"Unknown LLM provider: {provider_type}")
    logger.info("llm_provider_initialized", provider=provider_type)
    return _provider_instance
