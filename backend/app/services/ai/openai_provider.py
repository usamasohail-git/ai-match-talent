"""
OpenAI LLM provider implementation.
"""

import json
from typing import Any

import structlog
from openai import AsyncOpenAI

from app.config import get_settings
from app.services.ai import (
    BaseLLMProvider,
    LLMConfig,
    LLMMessage,
    LLMProviderType,
    LLMResponse,
)

logger = structlog.get_logger(__name__)
settings = get_settings()


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider."""

    provider_type = LLMProviderType.OPENAI

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.default_model = settings.OPENAI_MODEL

    async def generate(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> LLMResponse:
        """Generate completion using OpenAI API."""
        config = config or LLMConfig()
        model = config.model or self.default_model

        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                top_p=config.top_p,
            )

            choice = response.choices[0]
            return LLMResponse(
                content=choice.message.content or "",
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                    "total_tokens": response.usage.total_tokens if response.usage else 0,
                },
                finish_reason=choice.finish_reason or "stop",
                raw_response=response,
            )
        except Exception as e:
            logger.error("openai_generation_failed", error=str(e))
            raise

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        schema: dict[str, Any],
        config: LLMConfig | None = None,
    ) -> dict[str, Any]:
        """Generate structured JSON output using OpenAI."""
        config = config or LLMConfig()
        config.response_format = {"type": "json_object"}

        # Append schema instruction to system message
        schema_instruction = (
            f"\nRespond ONLY with valid JSON matching this schema:\n"
            f"```json\n{json.dumps(schema, indent=2)}\n```"
        )

        enhanced_messages = list(messages)
        if enhanced_messages and enhanced_messages[0].role == "system":
            enhanced_messages[0] = LLMMessage(
                role="system",
                content=enhanced_messages[0].content + schema_instruction,
            )
        else:
            enhanced_messages.insert(0, LLMMessage(
                role="system",
                content=f"You are a helpful assistant. {schema_instruction}",
            ))

        response = await self.generate(enhanced_messages, config)

        try:
            return json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.error("json_parse_failed", content=response.content[:200], error=str(e))
            raise ValueError(f"Failed to parse structured response: {e}")
