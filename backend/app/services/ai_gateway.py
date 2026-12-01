"""Optional 100% Free AI Gateway (Gemini Free Tier / Groq / local Ollama) with zero-failure fallback.

If no API key is configured—or if the internet/provider is down during a live demo—`ask_llm()` returns
`None` cleanly so our deterministic grounded engine answers immediately at $0 cost.
"""
from __future__ import annotations

import httpx

from app.config import settings


def ask_llm(system_prompt: str, user_prompt: str, *, timeout: float = 12.0) -> str | None:
    """Send a prompt to whichever free provider is configured, or return None for local deterministic mode."""
    try:
        if settings.gemini_api_key:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={settings.gemini_api_key}"
            )
            payload = {
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 700},
            }
            with httpx.Client(timeout=timeout) as client:
                res = client.post(url, json=payload)
                res.raise_for_status()
                data = res.json()
                return data["candidates"][0]["content"]["parts"][0]["text"].strip()

        if settings.groq_api_key:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {settings.groq_api_key}"}
            payload = {
                "model": "llama-3.3-70b-versatile",
                "temperature": 0.2,
                "max_tokens": 700,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            with httpx.Client(timeout=timeout) as client:
                res = client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                return res.json()["choices"][0]["message"]["content"].strip()

        if settings.ollama_base_url:
            url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
            payload = {
                "model": settings.ollama_model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            with httpx.Client(timeout=timeout) as client:
                res = client.post(url, json=payload)
                res.raise_for_status()
                return res.json()["message"]["content"].strip()
    except Exception:
        return None

    return None
