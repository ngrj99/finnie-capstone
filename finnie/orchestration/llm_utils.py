# finnie/orchestration/llm_utils.py
from __future__ import annotations
import os, time
from time import perf_counter
from openai import OpenAI

def _get_client() -> OpenAI:
    # Prefer env var; OpenAI() will also read OPENAI_API_KEY if set.
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Export it or put it in a .env loaded at startup."
        )
    return OpenAI(api_key=key)

def ask_llm(prompt: str, system: str | None = None, model: str = "gpt-4o-mini") -> str:
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})

    last_err = None
    for attempt in range(3):
        t0 = perf_counter()
        try:
            client = _get_client()  # lazy, reads env at call time
            resp = client.chat.completions.create(
                model=model,
                messages=msgs,
                temperature=0.3,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"LLM request failed after retries. Last error: {last_err}")
