"""Data shapes for requests, model output and responses (validated by Pydantic)."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

Voice = Literal["calm", "bold", "poetic"]


class GenerateRequest(BaseModel):
    theme: str = Field(min_length=2, max_length=80, examples=["letting go"])
    mood: str = Field(default="reflective", min_length=2, max_length=40, examples=["bittersweet"])
    voice: Voice = "poetic"
    creativity: float = Field(default=0.8, ge=0.0, le=1.5, description="Model temperature")

    @field_validator("theme", "mood")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("must contain at least 2 characters")
        return value


class LLMOutput(BaseModel):
    """What we require the model to return. Anything else is rejected and retried."""

    quotes: list[str] = Field(min_length=3)
    caption: str = Field(min_length=10)
    hashtags: list[str] = Field(min_length=3)

    @field_validator("quotes")
    @classmethod
    def clean_quotes(cls, quotes: list[str]) -> list[str]:
        cleaned = [q.strip().strip('"\u201c\u201d').strip() for q in quotes if q and q.strip()]
        if len(cleaned) < 3:
            raise ValueError("need 3 non-empty quotes")
        return cleaned[:3]

    @field_validator("hashtags")
    @classmethod
    def clean_hashtags(cls, tags: list[str]) -> list[str]:
        result: list[str] = []
        for tag in tags:
            tag = "#" + "".join(tag.split()).lstrip("#")
            if len(tag) > 1 and tag.lower() not in {t.lower() for t in result}:
                result.append(tag)
        return result[:15]


class CopyMatch(BaseModel):
    quote_index: int
    matched_quote: str
    score: float


class Flags(BaseModel):
    possible_copies: list[CopyMatch] = []


class GenerateResponse(BaseModel):
    request_id: str
    quotes: list[str]
    caption: str
    hashtags: list[str]
    flags: Flags
    prompt_version: str
    model: str
    latency_ms: int


class FeedbackRequest(BaseModel):
    request_id: str = Field(min_length=4)
    rating: Literal["up", "down"]
    edited_text: Optional[str] = Field(default=None, max_length=2000)
