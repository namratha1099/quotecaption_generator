#!/usr/bin/env bash
# Creates the sprint milestones and the 14 tickets as GitHub Issues.
# Needs the free GitHub CLI: https://cli.github.com  (run `gh auth login` once first)
# Run from inside your cloned repo:  bash scripts/create_issues.sh
set -euo pipefail

REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
echo "Creating milestones and issues in $REPO"

gh api "repos/$REPO/milestones" -f title="Sprint 1" -f description="Writers can generate quotes, caption and hashtags" >/dev/null
gh api "repos/$REPO/milestones" -f title="Sprint 2" -f description="Safe, original, measured and deployed" >/dev/null

issue () {  # title, milestone, body
  gh issue create --title "$1" --milestone "$2" --body "$3" >/dev/null
  echo "  created: $1"
}

issue "QCG-1: Repo setup, folder structure, linting, CI skeleton" "Sprint 1" "pyproject.toml, requirements, .gitignore, GitHub Actions running ruff + pytest."
issue "QCG-2: LLM client for Ollama / Groq / Gemini" "Sprint 1" "app/config.py and app/llm_client.py with FakeLLM for tests."
issue "QCG-3: Prompt v1 and few-shot examples per voice" "Sprint 1" "prompts/v1.txt, prompts/examples.json, app/prompt_builder.py."
issue "QCG-4: Generation pipeline with JSON parsing and retry" "Sprint 1" "app/schemas.py and app/generator.py. Acceptance: 3 quotes, caption, hashtags; one retry on bad JSON."
issue "QCG-5: Evaluation set and scoring script" "Sprint 1" "eval/eval_set.csv (20+ cases) and eval/run_eval.py with rule checks."
issue "QCG-6: Streamlit UI" "Sprint 1" "streamlit_app.py: form, results with copy buttons, error messages."
issue "QCG-7: Unit tests for generator and components" "Sprint 1" "tests/test_generator.py and tests/test_components.py."
issue "QCG-8: Safety filter for input and output" "Sprint 2" "app/safety.py + data/blocked_terms.txt, incl. prompt-injection phrases."
issue "QCG-9: Originality check against known quotes" "Sprint 2" "app/originality.py + data/known_quotes.txt; flag similarity >= 0.8."
issue "QCG-10: FastAPI endpoints and SQLite feedback" "Sprint 2" "app/main.py, app/storage.py: /generate, /feedback, /stats, /health."
issue "QCG-11: Structured logging of latency, model and prompt version" "Sprint 2" "JSON log line per generation."
issue "QCG-12: Prompt v2 from eval results" "Sprint 2" "Create prompts/v2.txt, run eval for v1 and v2, record results in README."
issue "QCG-13: Dockerfile and deploy to Streamlit Community Cloud" "Sprint 2" "Live demo link in README."
issue "QCG-14: API tests and user acceptance test with 3-5 people" "Sprint 2" "tests/test_api.py; record UAT feedback in docs/UAT.md."

echo "Done. Open the Issues tab, then create a Project board (Projects > New > Board) and add these issues."
