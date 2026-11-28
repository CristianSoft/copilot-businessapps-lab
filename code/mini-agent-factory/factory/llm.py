"""
Model providers.

- MockLLM: deterministic, offline. Each agent supplies its own mock output, so the whole factory
  runs end to end (demos, tests, CI) without credentials or cost.
- FoundryLLM: calls a model deployed in Microsoft Foundry / Azure OpenAI through the OpenAI-compatible
  v1 endpoint, authenticated with Microsoft Entra ID (no keys) or an API key.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable, Protocol


@dataclass
class LLMResponse:
    text: str
    model: str
    input_tokens: int
    output_tokens: int


class LLMProvider(Protocol):
    name: str

    def complete(self, system: str, user: str, *, mock: Callable[[], str], json_mode: bool = False) -> LLMResponse: ...


def estimate_tokens(text: str) -> int:
    """Rough token estimate (~4 characters per token) used when a provider does not report usage."""
    return max(1, len(text) // 4)


class MockLLM:
    name = "mock"

    def __init__(self, model: str = "mock-model") -> None:
        self.model = model

    def complete(self, system: str, user: str, *, mock: Callable[[], str], json_mode: bool = False) -> LLMResponse:
        text = mock()
        return LLMResponse(text=text, model=self.model,
                           input_tokens=estimate_tokens(system + user), output_tokens=estimate_tokens(text))


class FoundryLLM:
    """Microsoft Foundry (Azure OpenAI) chat completions via the OpenAI SDK."""

    name = "foundry"

    def __init__(self, endpoint: str | None = None, deployment: str | None = None, api_key: str | None = None) -> None:
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - only when the optional dependency is missing
            raise RuntimeError("Install the 'foundry' extra: pip install -e .[foundry]") from exc

        endpoint = (endpoint or os.environ["FOUNDRY_ENDPOINT"]).rstrip("/")
        self.model = deployment or os.environ.get("FOUNDRY_DEPLOYMENT", "gpt-4.1-mini")
        api_key = api_key or os.environ.get("FOUNDRY_API_KEY")

        if api_key:
            self._client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=api_key)
        else:
            # Keyless: Entra ID token for Cognitive Services (managed identity in Azure, az login locally).
            from azure.identity import DefaultAzureCredential, get_bearer_token_provider

            token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default")
            self._client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)

    def complete(self, system: str, user: str, *, mock: Callable[[], str], json_mode: bool = False) -> LLMResponse:
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
            **kwargs,
        )
        usage = resp.usage
        text = resp.choices[0].message.content or ""
        return LLMResponse(
            text=text,
            model=self.model,
            input_tokens=usage.prompt_tokens if usage else estimate_tokens(system + user),
            output_tokens=usage.completion_tokens if usage else estimate_tokens(text),
        )


def get_provider(name: str) -> LLMProvider:
    if name == "mock":
        return MockLLM()
    if name == "foundry":
        return FoundryLLM()
    raise ValueError(f"Unknown provider '{name}'. Use 'mock' or 'foundry'.")
