"""
Anthropic LLM provider implementation.
"""

import json
from typing import Any

import structlog
from anthropic import AsyncAnthropic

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


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude API provider."""

    provider_type = LLMProviderType.ANTHROPIC

    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.default_model = settings.ANTHROPIC_MODEL

    async def generate(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> LLMResponse:
        """Generate completion using Anthropic API."""
        config = config or LLMConfig()
        model = config.model or self.default_model

        # Separate system message from conversation
        system_msg = ""
        conversation = []
        for msg in messages:
            if msg.role == "system":
                system_msg = msg.content
            else:
                conversation.append({"role": msg.role, "content": msg.content})

        if not conversation:
            conversation = [{"role": "user", "content": "Hello"}]

        try:
            response = await self.client.messages.create(
                model=model,
                max_tokens=config.max_tokens,
                system=system_msg if system_msg else "You are a helpful assistant.",
                messages=conversation,
                temperature=config.temperature,
                top_p=config.top_p,
            )

            content = ""
            for block in response.content:
                if hasattr(block, "text"):
                    content += block.text

            return LLMResponse(
                content=content,
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
                },
                finish_reason=response.stop_reason or "stop",
                raw_response=response,
            )
        except Exception as e:
            logger.error("anthropic_generation_failed", error=str(e))
            raise

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        schema: dict[str, Any],
        config: LLMConfig | None = None,
    ) -> dict[str, Any]:
        """Generate structured JSON using Anthropic."""
        schema_instruction = (
            f"\nRespond ONLY with valid JSON matching this schema:\n"
            f"```json\n{json.dumps(schema, indent=2)}\n```\n"
            f"Do not include any text outside the JSON object."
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

        # Extract JSON from response
        content = response.content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error("json_parse_failed", content=content[:200], error=str(e))
            raise ValueError(f"Failed to parse structured response: {e}")
