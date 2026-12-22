"""Saves generations and user feedback in SQLite (a free, file-based database)."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.schemas import FeedbackRequest, GenerateRequest, GenerateResponse

SCHEMA = """
CREATE TABLE IF NOT EXISTS generations (
    request_id     TEXT PRIMARY KEY,
    created_at     TEXT NOT NULL,
    theme          TEXT NOT NULL,
    mood           TEXT NOT NULL,
    voice          TEXT NOT NULL,
    output_json    TEXT NOT NULL,
    model          TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    latency_ms     INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS feedback (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id  TEXT NOT NULL REFERENCES generations(request_id),
    created_at  TEXT NOT NULL,
    rating      TEXT NOT NULL,
    edited_text TEXT
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Storage:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def save_generation(self, request: GenerateRequest, response: GenerateResponse) -> None:
        output = {"quotes": response.quotes, "caption": response.caption,
                  "hashtags": response.hashtags, "flags": response.flags.model_dump()}
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO generations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (response.request_id, _now(), request.theme, request.mood, request.voice,
                 json.dumps(output), response.model, response.prompt_version, response.latency_ms),
            )

    def generation_exists(self, request_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM generations WHERE request_id = ?",
                               (request_id,)).fetchone()
        return row is not None

    def save_feedback(self, feedback: FeedbackRequest) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO feedback (request_id, created_at, rating, edited_text) VALUES (?, ?, ?, ?)",
                (feedback.request_id, _now(), feedback.rating, feedback.edited_text),
            )

    def feedback_summary(self) -> dict:
        with self._connect() as conn:
            rows = conn.execute("SELECT rating, COUNT(*) FROM feedback GROUP BY rating").fetchall()
        counts = {"up": 0, "down": 0, **dict(rows)}
        total = counts["up"] + counts["down"]
        return {**counts, "total": total,
                "approval_rate": round(counts["up"] / total, 3) if total else None}
