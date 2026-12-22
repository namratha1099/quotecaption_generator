"""FastAPI backend.

Run:   uvicorn app.main:app --reload
Docs:  http://localhost:8000/docs  (interactive API page, free with FastAPI)
"""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

from app.config import get_settings
from app.generator import GenerationError, QuoteGenerator, UnsafeInputError, build_generator
from app.llm_client import LLMError
from app.schemas import FeedbackRequest, GenerateRequest, GenerateResponse
from app.storage import Storage

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

app = FastAPI(
    title="Quote and Caption Generator",
    description="Generates original quotes, an Instagram caption and hashtags from a theme and mood.",
    version="1.0.0",
)


@lru_cache
def get_generator() -> QuoteGenerator:
    return build_generator()


@lru_cache
def get_storage() -> Storage:
    return Storage(get_settings().db_path)


GeneratorDep = Annotated[QuoteGenerator, Depends(get_generator)]
StorageDep = Annotated[Storage, Depends(get_storage)]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest, generator: GeneratorDep, storage: StorageDep) -> GenerateResponse:
    try:
        response = generator.generate(request)
    except UnsafeInputError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except GenerationError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error
    except LLMError as error:
        raise HTTPException(status_code=503, detail=f"Model unavailable: {error}") from error
    storage.save_generation(request, response)
    return response


@app.post("/feedback", status_code=201)
def feedback(feedback: FeedbackRequest, storage: StorageDep) -> dict:
    if not storage.generation_exists(feedback.request_id):
        raise HTTPException(status_code=404, detail="Unknown request_id")
    storage.save_feedback(feedback)
    return {"saved": True}


@app.get("/stats")
def stats(storage: StorageDep) -> dict:
    return storage.feedback_summary()
