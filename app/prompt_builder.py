"""Builds the system and user prompts from versioned template files.

Prompts live in /prompts (not in code) so they can be reviewed, compared and
rolled back like any other change: prompts/v1.txt, prompts/v2.txt, ...
"""

from __future__ import annotations

import json
from pathlib import Path
from string import Template

from app.config import ROOT
from app.schemas import GenerateRequest

PROMPTS_DIR = ROOT / "prompts"


class PromptBuilder:
    def __init__(self, version: str = "v1", prompts_dir: Path = PROMPTS_DIR):
        template_file = prompts_dir / f"{version}.txt"
        if not template_file.exists():
            raise FileNotFoundError(f"No prompt template found at {template_file}")
        self.version = version
        self.template = Template(template_file.read_text(encoding="utf-8"))
        data = json.loads((prompts_dir / "examples.json").read_text(encoding="utf-8"))
        self.voice_rules: dict[str, str] = data["voice_rules"]
        self.examples: dict[str, list[dict]] = data["examples"]

    def build(self, request: GenerateRequest) -> tuple[str, str]:
        examples = "\n".join(
            f'- Theme "{ex["theme"]}", mood "{ex["mood"]}": {ex["quote"]}'
            for ex in self.examples[request.voice]
        )
        system = self.template.substitute(
            voice_rule=self.voice_rules[request.voice],
            examples=examples,
        )
        user = (
            f"Theme: {request.theme}\n"
            f"Mood: {request.mood}\n"
            f"Voice: {request.voice}\n"
            "Return only the JSON object."
        )
        return system, user
