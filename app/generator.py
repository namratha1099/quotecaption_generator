"""The main pipeline: validate -> build prompt -> call model -> parse -> check -> respond."""

from __future__ import annotations

import json
import logging
import re
import time
import uuid

from pydantic import ValidationError

from app.llm_client import LLMClient
from app.originality import OriginalityChecker
from app.prompt_builder import PromptBuilder
from app.safety import SafetyFilter
from app.schemas import Flags, GenerateRequest, GenerateResponse, LLMOutput

logger = logging.getLogger("quote_generator")

MAX_ATTEMPTS = 2  # first try + one retry if the model returns broken JSON


class UnsafeInputError(Exception):
    """The user's theme or mood broke the safety rules."""


class GenerationError(Exception):
    """The model did not return usable or safe output."""


def parse_llm_json(raw: str) -> dict:
    """Pull the JSON object out of a model reply, even if it added ``` fences or chatter."""
    text = re.sub(r"```(?:json)?", "", raw).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON object found in model reply")
    return json.loads(text[start:end + 1])


class QuoteGenerator:
    def __init__(self, llm: LLMClient, prompt_builder: PromptBuilder,
                 safety: SafetyFilter, originality: OriginalityChecker):
        self.llm = llm
        self.prompt_builder = prompt_builder
        self.safety = safety
        self.originality = originality

    def generate(self, request: GenerateRequest) -> GenerateResponse:
        request_id = uuid.uuid4().hex[:12]
        started = time.perf_counter()

        problems = self.safety.find_problems(request.theme, request.mood)
        if problems:
            raise UnsafeInputError(f"Input not allowed (matched: {', '.join(problems)})")

        system, user = self.prompt_builder.build(request)
        output = self._call_with_retry(system, user, request.creativity, request_id)

        if not self.safety.is_safe(*output.quotes, output.caption, *output.hashtags):
            raise GenerationError("The model's output failed the safety check. Please try again.")

        copies = self.originality.find_copies(output.quotes)
        latency_ms = int((time.perf_counter() - started) * 1000)

        logger.info(json.dumps({
            "event": "generation", "request_id": request_id, "model": self.llm.model,
            "prompt_version": self.prompt_builder.version, "voice": request.voice,
            "latency_ms": latency_ms, "possible_copies": len(copies),
        }))

        return GenerateResponse(
            request_id=request_id,
            quotes=output.quotes,
            caption=output.caption,
            hashtags=output.hashtags,
            flags=Flags(possible_copies=copies),
            prompt_version=self.prompt_builder.version,
            model=self.llm.model,
            latency_ms=latency_ms,
        )

    def _call_with_retry(self, system: str, user: str, temperature: float,
                         request_id: str) -> LLMOutput:
        message = user
        last_error: Exception | None = None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            raw = self.llm.complete(system, message, temperature=temperature)
            try:
                return LLMOutput.model_validate(parse_llm_json(raw))
            except (ValueError, ValidationError) as error:
                last_error = error
                logger.warning(json.dumps({"event": "bad_model_output", "request_id": request_id,
                                           "attempt": attempt, "error": str(error)[:200]}))
                message = (user + "\n\nYour previous reply was not valid. Reply with ONLY the "
                           'JSON object: {"quotes": [3 strings], "caption": "...", "hashtags": [...]}')
        raise GenerationError(f"Model returned invalid output twice: {last_error}")


def build_generator(settings=None) -> QuoteGenerator:
    """Wire up the real generator from settings (used by the API, UI and eval script)."""
    from app.config import get_settings
    from app.llm_client import build_client

    settings = settings or get_settings()
    return QuoteGenerator(
        llm=build_client(settings),
        prompt_builder=PromptBuilder(settings.prompt_version),
        safety=SafetyFilter(),
        originality=OriginalityChecker(settings.originality_threshold),
    )
