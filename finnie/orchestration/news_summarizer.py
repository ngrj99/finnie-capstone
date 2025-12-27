from __future__ import annotations
from typing import List, Dict
from finnie.orchestration.llm_utils import ask_llm

def summarize_headlines(symbol: str, items: List[Dict[str, str]]) -> str:
    """
    Takes normalized news items and returns a short neutral summary.
    """
    if not items:
        return "No recent headlines found."

    lines = []
    for i, it in enumerate(items[:6], 1):
        lines.append(f"{i}. {it.get('title','')} ({it.get('source','')})")

    prompt = f"""You are a neutral financial-news summarizer.
Given headlines about {symbol}, write 3-5 bullet points summarizing themes.
Do NOT give investment advice. Do NOT speculate beyond headlines.

Headlines:
{chr(10).join(lines)}"""

    return ask_llm(prompt, system="Be concise and neutral.")
