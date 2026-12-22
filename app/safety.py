"""A simple, free safety filter.

It blocks inputs and outputs containing phrases from data/blocked_terms.txt,
including common prompt-injection phrases. This is a starter filter; a later
ticket can add a moderation model (for example Llama Guard, free in Ollama).
"""

from __future__ import annotations

import re
from pathlib import Path

from app.config import ROOT

BLOCKED_TERMS_FILE = ROOT / "data" / "blocked_terms.txt"


class SafetyFilter:
    def __init__(self, terms_file: Path = BLOCKED_TERMS_FILE):
        terms = [
            line.strip().lower()
            for line in terms_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        # \b = word boundary, so "kill" blocks "kill" but not "skill"
        self.patterns = [(term, re.compile(rf"\b{re.escape(term)}\b")) for term in terms]

    def find_problems(self, *texts: str) -> list[str]:
        combined = " ".join(texts).lower()
        return [term for term, pattern in self.patterns if pattern.search(combined)]

    def is_safe(self, *texts: str) -> bool:
        return not self.find_problems(*texts)
