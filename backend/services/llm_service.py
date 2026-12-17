"""Unified LLM integration supporting Groq API (primary) and existing Gemini API (fallback)."""

import json
import re
from typing import Any, Dict, Optional, Tuple

from google import genai
from google.genai import types
from groq import Groq

from backend.config import get_settings


def _extract_json_block(text: str) -> Optional[Dict[str, Any]]:
    """Parse raw or markdown-fenced JSON returned by an LLM."""
    if not text:
        return None
    cleaned = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fenced:
        cleaned = fenced.group(1)
    else:
        brace_match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(1)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None


def generate_structured_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
) -> Tuple[Optional[Dict[str, Any]], str]:
    """Request structured JSON from Groq (if configured) or Gemini (fallback).

    Returns (parsed_dict_or_none, provider_used).
    """
    settings = get_settings()

    # 1. Try Groq API if GROQ_API_KEY is configured
    if settings.GROQ_API_KEY:
        try:
            client = Groq(api_key=settings.GROQ_API_KEY, timeout=settings.API_TIMEOUT_SECONDS)
            completion = client.chat.completions.create(
                model=settings.GROQ_MODEL,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = completion.choices[0].message.content or ""
            parsed = _extract_json_block(content)
            if parsed is not None:
                return parsed, f"groq:{settings.GROQ_MODEL}"
        except Exception as exc:
            print(f"Groq LLM fallback triggered: {exc}")

    # 2. Fallback to existing Gemini integration if GEMINI_API_KEY is configured
    if settings.GEMINI_API_KEY:
        g_client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=int(settings.API_TIMEOUT_SECONDS * 1000)),
        )
        prompt = f"{system_prompt}\n\nReturn valid JSON only.\n\n{user_prompt}"
        candidate_models = list(
            dict.fromkeys([
                settings.GEMINI_MODEL,
                "gemini-3.1-flash-lite-preview",
                "gemini-3-flash-preview",
                "gemini-flash-latest",
            ])
        )
        for model_name in candidate_models:
            try:
                response = g_client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=temperature,
                    ),
                )
                parsed = _extract_json_block(response.text or "")
                if parsed is not None:
                    return parsed, f"gemini:{model_name}"
            except Exception as exc:
                print(f"Gemini LLM fallback triggered ({model_name}): {exc}")

    return None, "deterministic"
