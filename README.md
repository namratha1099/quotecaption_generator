# Quote & Caption Generator

![CI](https://github.com/YOUR-USERNAME/quote-caption-generator/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A GenAI tool that turns a **theme, mood and brand voice** into **3 original quotes, an Instagram caption
and hashtags** in seconds. It has safety filtering, a copied-quote check, an evaluation suite, and
runs completely free on a local model.

**Live demo:** https://namsquotecaption-generator.streamlit.app/

![Demo](docs/demo.gif)

## Features

- **3 voices**: calm, bold, poetic, each guided by its own few-shot examples
- **Structured output**: model replies are parsed as JSON and validated by Pydantic, with an automatic retry
- **Originality check**: flags quotes too close to well-known quotes
- **Safety filter**: blocks unsafe themes, unsafe output and prompt-injection attempts
- **Free and swappable models**: Ollama (local), Groq or Gemini free tiers, chosen with one setting
- **Versioned prompts**: `prompts/v1.txt`, compared with an evaluation set
- **REST API**: FastAPI with `/generate`, `/feedback`, `/stats` and interactive docs
- **Feedback loop**: thumbs up/down saved to SQLite, with approval rate at `/stats`
- **Tested**: 22 tests with a fake model, plus lint, running in GitHub Actions on every push

## Architecture

```
Streamlit UI / REST API
        │
        ▼
QuoteGenerator: safety check → prompt builder → LLM → JSON parse + retry → safety check → originality check
        │
        ▼
SQLite (generations, feedback) + structured logs
```

More detail: [docs/DESIGN.md](docs/DESIGN.md) · Requirements: [docs/PRD.md](docs/PRD.md)

## Tech stack

Python · Ollama · Groq / Gemini (OpenAI-compatible APIs) · Pydantic · FastAPI · Streamlit · SQLite ·
pytest · Ruff · GitHub Actions · Docker

## Quick start

```bash
# 1. Free local model
ollama pull llama3.2:3b

# 2. Install
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                # Windows: copy .env.example .env

# 3. Run
pytest                                  # 22 tests, no model needed
streamlit run streamlit_app.py          # web app  → http://localhost:8501
uvicorn app.main:app --reload           # REST API → http://localhost:8000/docs
python -m eval.run_eval                 # evaluation report
```

Full beginner guide, including GitHub and free deployment: **[docs/STEP_BY_STEP.md](docs/STEP_BY_STEP.md)**

## API example

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"theme": "letting go", "mood": "bittersweet", "voice": "poetic"}'
```

```json
{
  "request_id": "3f9c1a2b7d4e",
  "quotes": ["…", "…", "…"],
  "caption": "…",
  "hashtags": ["#lettinggo", "#healing", "…"],
  "flags": {"possible_copies": []},
  "prompt_version": "v1",
  "model": "llama3.2:3b",
  "latency_ms": 4210
}
```

## Evaluation

20 theme/mood/voice cases in `eval/eval_set.csv`, scored on the product rules:

| Rule | v1 (llama3.2:3b) | 
|------|------------------|
| 3 quotes returned | 19/20 |
| Quotes 8–25 words | 15/20 |
| Caption 40–120 words | 11/20 |
| 8–15 hashtags | 19/20 |
| No copied quotes | 19/20 |
| **All rules** | 10/20 |
| Median latency | 11.1 |

| Rule | v2 | 
|------|------------------|
| 3 quotes returned | 20/20 |
| Quotes 5–20 words | 14/20 |
| Caption 60–100 words | 17/20 |
| 8–15 hashtags | 18/20 |
| No copied quotes | 20/20 |
| **All rules** | 11/20 |
| Median latency | 9.5 |

## Project structure

```
app/            core logic: config, LLM client, prompts, generator, safety, originality, storage, API
prompts/        versioned prompt templates and few-shot examples
data/           known quotes and blocked terms (editable lists)
eval/           evaluation set and scoring script
tests/          pytest suite (uses a fake model)
docs/           PRD, design, step-by-step guide
streamlit_app.py  web UI
```

## How this was built

Run as a two-sprint project: PRD → design → 14 tickets in GitHub Issues → one branch and pull request
per ticket → CI on every PR → evaluation before each prompt change → deployment.

## Roadmap

- [ ] Prompt v2 compared against v1 on the eval set
- [ ] Moderation model (Llama Guard) for safety
- [ ] Embedding-based originality check
- [ ] Larger known-quotes list from a public-domain dataset

## License

MIT
