"""Configuration constants and runtime settings for Crema HR & HSE Policy RAG."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_CACHE_DIR = PROJECT_ROOT / "data" / "cache"
INGESTED_DIR = PROJECT_ROOT / "data" / "ingested"
EVAL_DIR = PROJECT_ROOT / "eval"

CHUNKER_VERSION = "1.0.1"

DOC_NATURE_LABELS: dict[str, str] = {
    "consolidated_law": "[Văn bản pháp luật hợp nhất]",
    "legal_decree": "[Nghị định pháp luật]",
    "enterprise_reference": "[Tiêu chuẩn doanh nghiệp tham chiếu]",
    "synthetic_policy": "[Văn bản mẫu mô phỏng]",
}

# Gemini model settings (configured here for Stage 2+)
EMBEDDING_MODEL = os.getenv("CREMA_EMBEDDING_MODEL", "gemini-embedding-001")
EMBEDDING_OUTPUT_DIM = int(os.getenv("CREMA_EMBEDDING_DIM", "768"))
GENERATION_MODEL = os.getenv("CREMA_GENERATION_MODEL", "gemini-3.5-flash-lite")
REWRITER_MODEL = os.getenv("CREMA_REWRITER_MODEL", "gemini-3.5-flash-lite")
FALLBACK_FLASH_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.7-flash",
)

# Calibrated retrieval gates (calibrated on 36-item Calibration Set in Stage 4; tuned for everyday synonyms)
TAU_COSINE_REJECT = float(os.getenv("CREMA_TAU_COSINE_REJECT", "0.65"))
TAU_COSINE_FLOOR = float(os.getenv("CREMA_TAU_COSINE_FLOOR", "0.62"))

# Auth & storage settings (Stage 5)
DB_BACKEND = os.getenv("DB_BACKEND", "sqlite")
SQLITE_DB_PATH = PROJECT_ROOT / "data" / "crema_backlog.db"
K_ANONYMITY_MIN_HITS = 3
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "").strip()


def _get_env_with_reload(var_name: str) -> str | None:
    val = os.getenv(var_name, "").strip()
    if not val:
        load_dotenv(PROJECT_ROOT / ".env", override=False)
        val = os.getenv(var_name, "").strip()
    return val or None


def get_gemini_api_key() -> str | None:
    """Return primary GEMINI_API_KEY (API 1) from environment, reloading .env once if empty."""
    return _get_env_with_reload("GEMINI_API_KEY")


def get_gemini_api_key_2() -> str | None:
    """Return secondary GEMINI_API_KEY_2 (API 2) from environment, reloading .env once if empty."""
    return _get_env_with_reload("GEMINI_API_KEY_2")


def get_gemini_api_key_3() -> str | None:
    """Return tertiary GEMINI_API_KEY_3 (API 3) from environment, reloading .env once if empty."""
    return _get_env_with_reload("GEMINI_API_KEY_3")


def get_gemini_api_keys() -> list[str]:
    """Return deduplicated list of configured Gemini API keys in priority order."""
    keys: list[str] = []
    for key in (get_gemini_api_key(), get_gemini_api_key_2(), get_gemini_api_key_3()):
        if key and key not in keys:
            keys.append(key)
    return keys


def get_hr_api_key() -> str | None:
    """Return HR_API_KEY from environment, reloading .env once if empty."""
    return _get_env_with_reload("HR_API_KEY")


def get_admin_api_key() -> str | None:
    """Return ADMIN_API_KEY from environment, reloading .env once if empty."""
    return _get_env_with_reload("ADMIN_API_KEY")
