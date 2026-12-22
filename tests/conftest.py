"""Shared test helpers. Tests never call a real model: FakeLLM returns prepared replies."""

from __future__ import annotations

import json

import pytest

from app.generator import QuoteGenerator
from app.llm_client import FakeLLM
from app.originality import OriginalityChecker
from app.prompt_builder import PromptBuilder
from app.safety import SafetyFilter

GOOD_OUTPUT = {
    "quotes": [
        "Some goodbyes are quiet doors; you only hear them close years later, in the hallway of a song.",
        "I learned to carry the light of what ended without carrying the weight of why.",
        "Letting go was not losing you. It was finally giving my hands back to myself.",
    ],
    "caption": ("Letting go is rarely one big moment. It is a hundred small mornings where you choose "
                "yourself a little more than yesterday. Some days it feels like freedom, some days like "
                "grief, and both are allowed. What is one thing you have slowly learned to release? "
                "Tell us below and save this for the days you need a reminder."),
    "hashtags": ["#lettinggo", "#healing", "#quotes", "#selfgrowth", "#poetry",
                 "#moveon", "#innerpeace", "#dailyquotes", "#mindset", "#words"],
}


def good_reply() -> str:
    return json.dumps(GOOD_OUTPUT)


@pytest.fixture
def make_generator():
    def factory(replies: list[str]):
        llm = FakeLLM(replies)
        generator = QuoteGenerator(
            llm=llm,
            prompt_builder=PromptBuilder("v1"),
            safety=SafetyFilter(),
            originality=OriginalityChecker(threshold=0.8),
        )
        return generator, llm
    return factory
