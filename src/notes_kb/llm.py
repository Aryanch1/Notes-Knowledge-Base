"""Optional LLM answering. Used only when an API key env var is present.

Supports GEMINI_API_KEY (Google AI Studio, OpenAI-compatible endpoint) and
OPENAI_API_KEY. Uses only the standard library (urllib). Any failure falls
back to the extractive answer, so the tool never breaks offline.
"""
from __future__ import annotations
import json, os, urllib.request


def llm_available() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY"))


def compose_with_llm(question: str, context: str) -> str | None:
    gemini = os.environ.get("GEMINI_API_KEY")
    if gemini:
        url = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        key, model = gemini, "gemini-3.5-flash-lite"
    elif os.environ.get("OPENAI_API_KEY"):
        url = "https://api.openai.com/v1/chat/completions"
        key, model = os.environ["OPENAI_API_KEY"], "gpt-4o-mini"
    else:
        return None
    prompt = (f"Answer the question using only the notes below. Cite sources like [file.md (chunk 1)].\n\n"
              f"Notes:\n{context}\n\nQuestion: {question}")
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None
