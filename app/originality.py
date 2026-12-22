"""Flags generated quotes that are too close to well-known quotes.

Uses fuzzy text matching from Python's standard library, so it is free and
light. A later ticket can switch to sentence embeddings for meaning-level
matching (see README, roadmap).
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from pathlib import Path

from app.config import ROOT
from app.schemas import CopyMatch

KNOWN_QUOTES_FILE = ROOT / "data" / "known_quotes.txt"


def normalise(text: str) -> str:
    text = text.lower().replace("\u2019", "'")
    text = re.sub(r"[^a-z0-9' ]+", " ", text)
    return " ".join(text.split())


def similarity(a: str, b: str) -> float:
    """1.0 = identical, 0.0 = nothing in common. Also catches a famous quote hidden inside a longer one."""
    a, b = normalise(a), normalise(b)
    if not a or not b:
        return 0.0
    shorter, longer = sorted((a, b), key=len)
    if len(shorter.split()) >= 5 and shorter in longer:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


class OriginalityChecker:
    def __init__(self, threshold: float = 0.8, quotes_file: Path = KNOWN_QUOTES_FILE):
        self.threshold = threshold
        self.known_quotes = [
            line.strip()
            for line in quotes_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]

    def find_copies(self, quotes: list[str]) -> list[CopyMatch]:
        matches = []
        for index, quote in enumerate(quotes):
            best_score, best_match = 0.0, ""
            for known in self.known_quotes:
                score = similarity(quote, known)
                if score > best_score:
                    best_score, best_match = score, known
            if best_score >= self.threshold:
                matches.append(CopyMatch(quote_index=index, matched_quote=best_match,
                                         score=round(best_score, 3)))
        return matches
