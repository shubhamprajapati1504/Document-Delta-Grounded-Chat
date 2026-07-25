"""Configuration is environment-driven; no secrets belong in source control."""
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    similarity_threshold: float = float(os.getenv('DELTA_SIMILARITY_THRESHOLD', '0.55'))
    retrieval_limit: int = int(os.getenv('RETRIEVAL_LIMIT', '6'))
    gemini_api_key: str | None = os.getenv('GEMINI_API_KEY')
    gemini_model: str = os.getenv('GEMINI_MODEL', 'gemini-3.6-flash')
    llm_max_output_tokens: int = int(os.getenv('LLM_MAX_OUTPUT_TOKENS', '1024'))

settings = Settings()
