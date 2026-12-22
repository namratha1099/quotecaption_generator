"""Settings loaded from environment variables (or a local .env file).

Nothing secret is ever written in code: API keys come from the environment.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # reads .env in the project root if it exists

ROOT = Path(__file__).resolve().parent.parent

# Every provider below speaks the same "OpenAI-compatible" chat API,
# so one client works for all of them. Only the URL, key and model change.
PROVIDER_URLS = {
    "ollama": "http://localhost:11434/v1",                          # free, runs on your laptop
    "groq": "https://api.groq.com/openai/v1",                       # free tier, fast cloud
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai",  # free tier
}

DEFAULT_MODELS = {
    "ollama": "llama3.2:3b",
    # For groq and gemini, set LLM_MODEL to a current model from the provider's model list.
}


@dataclass(frozen=True)
class Settings:
    provider: str
    model: str
    api_key: str
    base_url: str
    prompt_version: str
    originality_threshold: float
    request_timeout: int
    db_path: Path


def get_settings() -> Settings:
    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    if provider not in PROVIDER_URLS:
        raise ValueError(f"LLM_PROVIDER must be one of {sorted(PROVIDER_URLS)}, got '{provider}'")

    model = os.getenv("LLM_MODEL", "").strip() or DEFAULT_MODELS.get(provider, "")
    if not model:
        raise ValueError(f"Set LLM_MODEL in your .env for provider '{provider}'")

    return Settings(
        provider=provider,
        model=model,
        api_key=os.getenv("LLM_API_KEY", "").strip(),
        base_url=os.getenv("LLM_BASE_URL", "").strip() or PROVIDER_URLS[provider],
        prompt_version=os.getenv("PROMPT_VERSION", "v1").strip(),
        originality_threshold=float(os.getenv("ORIGINALITY_THRESHOLD", "0.8")),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT", "120")),
        db_path=Path(os.getenv("DB_PATH", str(ROOT / "data" / "app.db"))),
    )
