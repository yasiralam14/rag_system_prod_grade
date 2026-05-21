from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


def _load_dotenv() -> None:
    """Load a simple .env file without requiring python-dotenv at import time."""
    env_path = os.path.join(os.getcwd(), ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    app_env: str
    log_level: str
    openrouter_api_key: str | None
    openrouter_model: str
    openrouter_base_url: str
    sec_user_agent: str
    fred_api_key: str | None
    database_url: str
    vector_collection: str
    max_sql_rows: int = 500
    retrieval_top_k: int = 6

    @classmethod
    def from_env(cls) -> Settings:
        _load_dotenv()
        return cls(
            app_env=os.getenv("APP_ENV", "local"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY") or None,
            openrouter_model=os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-v4-flash:free"),
            openrouter_base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            sec_user_agent=os.getenv(
                "SEC_USER_AGENT", "BankingRAGPortfolio/0.1 contact@example.com"
            ),
            fred_api_key=os.getenv("FRED_API_KEY") or None,
            database_url=os.getenv(
                "DATABASE_URL", "postgresql://bankrag:bankrag@localhost:5432/bankrag"
            ),
            vector_collection=os.getenv("VECTOR_COLLECTION", "filing_chunks_v1"),
            max_sql_rows=int(os.getenv("MAX_SQL_ROWS", "500")),
            retrieval_top_k=int(os.getenv("RETRIEVAL_TOP_K", "6")),
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()
