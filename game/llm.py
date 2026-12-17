"""AI provider wrapper: tries Gemini models in order, then local Ollama, with clear errors."""

import os

import requests
from dotenv import load_dotenv

load_dotenv()

GEMINI_MODELS = [m.strip() for m in os.getenv(
    "GEMINI_MODELS", "gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-3.5-flash").split(",") if m.strip()]
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
TIMEOUT_SECONDS = 60


class LLMError(Exception):
    """Raised when every AI provider failed or returned an empty response."""


_gemini_client = None


def _get_gemini_client():
    """Create the Gemini client once, or return None if no API key is set."""
    global _gemini_client
    if _gemini_client is None and os.getenv("GOOGLE_API_KEY"):
        from google import genai
        _gemini_client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    return _gemini_client


def _call_gemini(model, system_prompt, user_prompt, temperature, json_mode):
    """Call one Gemini model and return its text."""
    from google.genai import types
    client = _get_gemini_client()
    if client is None:
        raise LLMError("GOOGLE_API_KEY is not set")
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=temperature,
        response_mime_type="application/json" if json_mode else "text/plain",
    )
    response = client.models.generate_content(model=model, contents=user_prompt, config=config)
    return response.text


def _call_ollama(system_prompt, user_prompt, temperature, json_mode):
    """Call the local Ollama chat API and return its text."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "system", "content": system_prompt},
                     {"role": "user", "content": user_prompt}],
        "stream": False,
        "options": {"temperature": temperature, "num_predict": 400},
    }
    if json_mode:
        payload["format"] = "json"
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=TIMEOUT_SECONDS)
    r.raise_for_status()
    return r.json().get("message", {}).get("content", "")


def generate(system_prompt, user_prompt, temperature=0.7, json_mode=False):
    """Return (text, provider) from the first provider that gives a non-empty answer."""
    errors = []
    for model in GEMINI_MODELS:
        try:
            text = _call_gemini(model, system_prompt, user_prompt, temperature, json_mode)
            if text and text.strip():
                return text.strip(), f"gemini:{model}"
            errors.append(f"{model}: empty response")
        except Exception as e:  # network errors, quota (429), unknown model (404), etc.
            errors.append(f"{model}: {type(e).__name__}: {str(e)[:120]}")
            if "API key" in str(e) or "GOOGLE_API_KEY" in str(e):
                break  # no point trying other Gemini models with a bad key
    try:
        text = _call_ollama(system_prompt, user_prompt, temperature, json_mode)
        if text and text.strip():
            return text.strip(), f"ollama:{OLLAMA_MODEL}"
        errors.append("ollama: empty response")
    except Exception as e:
        errors.append(f"ollama: {type(e).__name__}: {str(e)[:120]}")
    raise LLMError("All AI providers failed -> " + " | ".join(errors))
