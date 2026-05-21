from __future__ import annotations

from functools import lru_cache

from bankrag.config import get_settings
from bankrag.fred import FredClient
from bankrag.llm import OpenRouterClient
from bankrag.retrieval import sample_filing_chunks
from bankrag.retrieval.vector_store import InMemoryVectorStore
from bankrag.sec import SecClient


@lru_cache(maxsize=1)
def get_vector_store() -> InMemoryVectorStore:
    store = InMemoryVectorStore()
    store.upsert(sample_filing_chunks())
    return store


@lru_cache(maxsize=1)
def get_chat_model() -> OpenRouterClient | None:
    settings = get_settings()
    if not settings.openrouter_api_key:
        return None
    return OpenRouterClient(
        api_key=settings.openrouter_api_key,
        model=settings.openrouter_model,
        base_url=settings.openrouter_base_url,
    )


def get_sec_client() -> SecClient:
    settings = get_settings()
    return SecClient(user_agent=settings.sec_user_agent)


def get_fred_client() -> FredClient:
    settings = get_settings()
    return FredClient(api_key=settings.fred_api_key)
