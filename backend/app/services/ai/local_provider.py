"""
Local LLM provider — connects to Ollama or any OpenAI-compatible local server.
"""
import json
from typing import Any
import structlog
import httpx
from app.config import get_settings
from app.services.ai import BaseLLMProvider, LLMConfig, LLMMessage, LLMProviderType, LLMResponse

logger = structlog.get_logger(__name__)
settings = get_settings()

class LocalLLMProvider(BaseLLMProvider):
    provider_type = LLMProviderType.LOCAL

    def __init__(self):
        self.base_url = settings.LOCAL_LLM_URL
        self.default_model = settings.LOCAL_LLM_MODEL

    async def generate(self, messages: list[LLMMessage], config: LLMConfig | None = None) -> LLMResponse:
        config = config or LLMConfig()
        model = config.model or self.default_model
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/v1/chat/completions",
                json={"model": model, "messages": [{"role": m.role, "content": m.content} for m in messages], "temperature": config.temperature, "max_tokens": config.max_tokens},
                timeout=180,
            )
            resp.raise_for_status()
            data = resp.json()
        choice = data["choices"][0]
        usage = data.get("usage", {})
        return LLMResponse(content=choice["message"]["content"], model=data.get("model", model), usage={"prompt_tokens": usage.get("prompt_tokens", 0), "completion_tokens": usage.get("completion_tokens", 0), "total_tokens": usage.get("total_tokens", 0)}, finish_reason=choice.get("finish_reason", "stop"), raw_response=data)

    async def generate_structured(self, messages: list[LLMMessage], schema: dict[str, Any], config: LLMConfig | None = None) -> dict[str, Any]:
        schema_instruction = f"\nRespond ONLY with valid JSON matching this schema:\n```json\n{json.dumps(schema, indent=2)}\n```"
        enhanced = list(messages)
        if enhanced and enhanced[0].role == "system":
            enhanced[0] = LLMMessage(role="system", content=enhanced[0].content + schema_instruction)
        else:
            enhanced.insert(0, LLMMessage(role="system", content=f"You are a helpful assistant.{schema_instruction}"))
        response = await self.generate(enhanced, config)
        content = response.content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])
        return json.loads(content)
