from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import streamlit as st

@dataclass
class ChatTurn:
    role: str  # "user" | "assistant"
    content: str
    citations: List[Dict[str, str]] = field(default_factory=list)
    agent: Optional[str] = None
    routed_on: Optional[str] = None  # "symbols" | "keywords" | "default"

def get_state():
    if "chat" not in st.session_state:
        st.session_state.chat: List[ChatTurn] = []
    if "portfolio" not in st.session_state:
        # simple starting schema; we’ll upgrade later
        st.session_state.portfolio = {"holdings": []}  # list of {"symbol": "AAPL", "shares": 10}
    return st.session_state
