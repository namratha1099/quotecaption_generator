# PRD: Quote and Caption Generator

**Owner:** Namratha · **Status:** MVP · **Timeline:** 2 sprints (4 weeks)

## Problem
Writing original quotes, captions and hashtags for an Instagram quotes page takes hours a day.
Writers want strong first drafts they only need to edit and approve.

## Goal
A tool that turns a theme, mood and brand voice into 3 original quotes, a caption and hashtags
in seconds, safely and without copying famous quotes.

## User stories (MVP)

| ID | Story | Acceptance criteria |
|----|-------|---------------------|
| US-1 | As a writer, I enter a theme and mood and get 3 quote options | 3 quotes, each 8–25 words, returned in under 8 s |
| US-2 | As a writer, I get a caption and hashtags | Caption 40–120 words; 8–15 hashtags |
| US-3 | As a writer, I choose a brand voice (calm, bold, poetic) | Tone changes visibly between voices |
| US-4 | As a writer, I can regenerate and copy text easily | Copy button on every item |
| US-5 | As the brand, we never publish copied quotes | Near-matches to known quotes are flagged |
| US-6 | As the brand, output is safe | Unsafe themes and outputs are blocked |
| US-7 | As the owner, I can see if the tool is useful | Thumbs up/down saved; approval rate visible at /stats |

## Success metrics
- ≥ 60% of generations rated thumbs-up
- ≥ 90% of eval cases pass all format rules
- 0 copied quotes published

## Out of scope (MVP)
Image generation, auto-posting to Instagram, multiple languages, user accounts.

## Risks
| Risk | Mitigation |
|------|------------|
| Model copies famous quotes | Originality check against `data/known_quotes.txt` |
| Unsafe or off-brand output | Safety filter on input and output; brand rules in prompt |
| Model returns broken JSON | Parse, validate with Pydantic, retry once |
| Cost | Free local model (Ollama) or free-tier APIs |
