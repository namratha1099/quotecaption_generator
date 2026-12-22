"""One small interface for talking to any language model.

The rest of the code only calls `complete(...)`, so switching from Ollama on
your laptop to a free cloud API is a settings change, not a code change.
"""

from __future__ import annotations

from typing import Protocol

import requests

from app.config import Settings


class LLMError(Exception):
    """The model could not be reached or returned an error."""


class LLMClient(Protocol):
    model: str

    def complete(self, system: str, user: str, temperature: float = 0.8) -> str: ...


class OpenAICompatibleClient:
    """Works with Ollama, Groq and Gemini through their OpenAI-compatible endpoints."""

    def __init__(self, base_url: str, model: str, api_key: str = "", timeout: int = 120):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def complete(self, system: str, user: str, temperature: float = 0.8) -> str:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            response = requests.post(f"{self.base_url}/chat/completions",
                                     json=payload, headers=headers, timeout=self.timeout)
        except requests.RequestException as error:
            raise LLMError(f"Could not reach the model at {self.base_url}: {error}") from error

        if response.status_code != 200:
            raise LLMError(f"Model API returned {response.status_code}: {response.text[:300]}")
        try:
            return response.json()["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, ValueError) as error:
            raise LLMError(f"Unexpected response shape: {response.text[:300]}") from error


class FakeLLM:
    """A pretend model for tests: returns prepared replies in order, no network needed."""

    def __init__(self, replies: list[str], model: str = "fake-model"):
        self.replies = list(replies)
        self.model = model
        self.calls: list[dict] = []

    def complete(self, system: str, user: str, temperature: float = 0.8) -> str:
        self.calls.append({"system": system, "user": user, "temperature": temperature})
        if not self.replies:
            raise LLMError("FakeLLM has no replies left")
        return self.replies.pop(0)


def build_client(settings: Settings) -> OpenAICompatibleClient:
    return OpenAICompatibleClient(
        base_url=settings.base_url,
        model=settings.model,
        api_key=settings.api_key,
        timeout=settings.request_timeout,
    )
