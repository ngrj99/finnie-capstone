# finnie/api/app.py
from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI
from pydantic import BaseModel

from finnie.orchestration.router import Router
from finnie.agents.compliance_agent import ComplianceGuardAgent

app = FastAPI(title="Finnie API", version="0.2.0")

router = Router()
guard = ComplianceGuardAgent()


class Citation(BaseModel):
    title: str
    snippet: str
    url: Optional[str] = None
    source: Optional[str] = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    agent_name: str
    routed_on: str
    output: str
    citations: List[Citation] = []
    compliance_flags: List[str] = []
    disclaimer_added: bool = False

@app.get("/")
def root():
    return {
        "name": "Finnie API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
        "chat": "/chat"
    }

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    rr = router.route(req.message)

    # Router currently returns only guarded output.
    # We’ll try to enrich citations by re-running the agent in a safe way:
    citations: List[Dict[str, Any]] = []
    flags: List[str] = []
    disclaimer_added = False

    # If your router exposes which agent was used, we can call it directly:
    # (This assumes Router has .market and .educator attributes like in your design.)
    try:
        if rr.agent_name == router.market.name:
            raw = router.market.handle(req.message)
            citations = raw.citations
            reviewed = guard.review(raw.content)
            flags = reviewed.flags
            disclaimer_added = reviewed.disclaimer_added
            output = reviewed.content
        elif rr.agent_name == router.educator.name:
            raw = router.educator.handle(req.message)
            citations = raw.citations
            reviewed = guard.review(raw.content)
            flags = reviewed.flags
            disclaimer_added = reviewed.disclaimer_added
            output = reviewed.content
        else:
            output = rr.output
    except Exception:
        # Fallback to router output if enrichment fails
        output = rr.output

    return ChatResponse(
        agent_name=rr.agent_name,
        routed_on=rr.routed_on,
        output=output,
        citations=[Citation(**c) for c in citations],
        compliance_flags=flags,
        disclaimer_added=disclaimer_added,
    )
