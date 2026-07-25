from __future__ import annotations
from dataclasses import dataclass
import os

@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int | None
    output_tokens: int | None
    estimated_cost_usd: float | None
    finish_reason: str | None = None

class LLMClient:
    """Provider seam. Calling it is explicit; the default system makes no network request."""
    def complete(self, prompt: str) -> LLMResult: raise NotImplementedError

class GeminiClient(LLMClient):
    def __init__(self, api_key: str, model: str, max_output_tokens: int = 700):
        self.api_key, self.model, self.max_output_tokens = api_key, model, max_output_tokens
    def complete(self, prompt: str) -> LLMResult:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=self.api_key)
        response = client.models.generate_content(model=self.model, contents=prompt, config=types.GenerateContentConfig(max_output_tokens=self.max_output_tokens, response_mime_type='application/json'))
        usage = getattr(response, 'usage_metadata', None)
        candidates = getattr(response, 'candidates', None) or []
        finish_reason = str(getattr(candidates[0], 'finish_reason', '')) or None if candidates else None
        return LLMResult(
            response.text or '{}', self.model,
            getattr(usage, 'prompt_token_count', None),
            getattr(usage, 'candidates_token_count', None), None,
            finish_reason,
        )

def gemini_from_env() -> GeminiClient | None:
    key=os.getenv('GEMINI_API_KEY')
    # Keep enough headroom for a multi-change answer plus its JSON envelope.
    return GeminiClient(key, os.getenv('GEMINI_MODEL','gemini-3.6-flash'), int(os.getenv('LLM_MAX_OUTPUT_TOKENS','1024'))) if key else None
