"""
LLM provider abstraction layer.

Defines the base interface for all LLM providers and common types.
Supports OpenAI, Anthropic, OpenRouter, and local LLM providers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class LLMProviderType(str, Enum):
    """Supported LLM provider types."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENROUTER = "openrouter"
    LOCAL = "local"


@dataclass
class LLMMessage:
    """Chat message for LLM interaction."""

    role: str  # "system", "user", "assistant"
    content: str


@dataclass
class LLMResponse:
    """Standardized LLM response."""

    content: str
    model: str
    usage: dict[str, int] = field(default_factory=dict)
    finish_reason: str = "stop"
    raw_response: Any = None


@dataclass
class LLMConfig:
    """Configuration for LLM requests."""

    model: str = ""
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 1.0
    response_format: dict[str, Any] | None = None


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers.

    All concrete providers must implement the generate method.
    """

    provider_type: LLMProviderType

    @abstractmethod
    async def generate(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> LLMResponse:
        """Generate a completion from the LLM.

        Args:
            messages: List of chat messages.
            config: Optional configuration overrides.

        Returns:
            Standardized LLM response.
        """
        ...

    @abstractmethod
    async def generate_structured(
        self,
        messages: list[LLMMessage],
        schema: dict[str, Any],
        config: LLMConfig | None = None,
    ) -> dict[str, Any]:
        """Generate a structured (JSON) response from the LLM.

        Args:
            messages: List of chat messages.
            schema: Expected JSON schema for the output.
            config: Optional configuration overrides.

        Returns:
            Parsed JSON response matching the schema.
        """
        ...

    async def health_check(self) -> bool:
        """Check if the provider is available."""
        try:
            response = await self.generate(
                messages=[LLMMessage(role="user", content="ping")],
                config=LLMConfig(max_tokens=5),
            )
            return bool(response.content)
        except Exception:
            return False
