# Design: Quote and Caption Generator

## Architecture

```
Streamlit UI (streamlit_app.py)        Any client (curl, Postman, other apps)
            │                                        │
            │ imports directly                       │ HTTP: POST /generate, /feedback
            ▼                                        ▼
                       QuoteGenerator  (app/generator.py)
   1. SafetyFilter.check(input)              app/safety.py   + data/blocked_terms.txt
   2. PromptBuilder.build(request)           app/prompt_builder.py + prompts/v1.txt, examples.json
   3. LLMClient.complete(system, user)       app/llm_client.py  (Ollama | Groq | Gemini)
   4. parse JSON → LLMOutput (retry once)    app/schemas.py
   5. SafetyFilter.check(output)
   6. OriginalityChecker.find_copies(quotes) app/originality.py + data/known_quotes.txt
   7. log + return GenerateResponse
            │
            ▼
   Storage (SQLite: generations, feedback)   app/storage.py
```

## Key decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Model access | One OpenAI-compatible client | Switch Ollama ↔ Groq ↔ Gemini with settings only |
| Output | JSON validated by Pydantic, one retry | Reliable UI; bad output never reaches users |
| Prompts | Versioned files in `/prompts` | Reviewable, comparable, easy rollback |
| Originality | Fuzzy string match (stdlib `difflib`) | Free, light; embeddings planned for v2 |
| Safety | Phrase list incl. prompt-injection phrases | Free starter; moderation model planned |
| Storage | SQLite | Zero setup; swap for Postgres later |
| Tests | `FakeLLM` replaces the model | Fast, free, deterministic CI |

## API

`POST /generate`
```json
{"theme": "letting go", "mood": "bittersweet", "voice": "poetic", "creativity": 0.8}
```
Response:
```json
{"request_id": "a1b2c3d4e5f6", "quotes": ["…","…","…"], "caption": "…",
 "hashtags": ["#…"], "flags": {"possible_copies": []},
 "prompt_version": "v1", "model": "llama3.2:3b", "latency_ms": 3400}
```

| Status | When |
|--------|------|
| 200 | Success |
| 400 | Unsafe theme or mood |
| 422 | Invalid request (missing theme, unknown voice) |
| 502 | Model output invalid twice or unsafe |
| 503 | Model unreachable |

`POST /feedback` `{"request_id": "...", "rating": "up" | "down", "edited_text": "..."}` → 201, or 404 for unknown id.
`GET /stats` → approval rate. `GET /health` → `{"status": "ok"}`.
