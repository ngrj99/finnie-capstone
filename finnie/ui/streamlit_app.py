from __future__ import annotations

import os
import requests
import streamlit as st

from finnie.ui.state import get_state, ChatTurn

# Optional: use your logger
try:
    from finnie.utils.logger import log
except Exception:
    import logging
    log = logging.getLogger("finnie.ui")

st.set_page_config(
    page_title="Finnie",
    page_icon="💹",
    layout="wide"
)

# -----------------------------
# API config
# -----------------------------
DEFAULT_API_BASE = "http://127.0.0.1:8000"
API_BASE = os.getenv("FINNIE_API_BASE", DEFAULT_API_BASE).rstrip("/")
CHAT_URL = f"{API_BASE}/chat"
HEALTH_URL = f"{API_BASE}/health"

DISCLAIMER = "This app is for educational purposes only and does not constitute financial advice."


def api_health() -> bool:
    """Return True if API is reachable."""
    try:
        r = requests.get(HEALTH_URL, timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def call_chat_api(message: str) -> dict:
    """
    POST /chat
    Expected response shape (recommended):
      {
        "agent_name": "...",
        "routed_on": "...",
        "output": "...",
        "citations": [...],
        "compliance_flags": [...]
      }
    """
    payload = {"message": message}
    resp = requests.post(CHAT_URL, json=payload, timeout=120)
    resp.raise_for_status()
    return resp.json()


def render_citations(citations):
    """Render citations nicely; supports optional url."""
    if not citations:
        return
    with st.expander("Sources / Citations", expanded=False):
        for i, c in enumerate(citations, 1):
            title = c.get("title", f"Source {i}")
            snippet = c.get("snippet", "")
            url = c.get("url", "")
            source = c.get("source", "")

            if url:
                st.markdown(f"{i}. **{title}** — [{url}]({url})")
            else:
                st.markdown(f"{i}. **{title}**")

            if source:
                st.caption(source)

            if snippet:
                st.write(snippet)


def chat_tab(state):
    st.subheader("Chat")

    # show API status
    ok = api_health()
    st.caption(f"API: {API_BASE}  |  status: {'✅ reachable' if ok else '❌ not reachable'}")

    # show prior conversation
    for turn in state.chat:
        with st.chat_message(turn.role):
            st.write(turn.content)
            if turn.role == "assistant":
                if turn.agent or turn.routed_on:
                    st.caption(f"agent={turn.agent} | routed_on={turn.routed_on}")
                render_citations(turn.citations)

    prompt = st.chat_input("Ask Finnie something… (e.g., “What is diversification?” or “quick view on AAPL”)")
    if not prompt:
        return

    # store user message
    state.chat.append(ChatTurn(role="user", content=prompt))

    out = ""
    rr_agent = ""
    rr_routed = ""
    rr_citations = []
    rr_flags = []

    # call API
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                res = call_chat_api(prompt)
                out = res.get("output", "")
                rr_agent = res.get("agent_name", "")
                rr_routed = res.get("routed_on", "")
                rr_citations = res.get("citations", []) or []
                rr_flags = res.get("compliance_flags", []) or []

                st.write(out)
                if rr_agent or rr_routed:
                    st.caption(f"agent={rr_agent} | routed_on={rr_routed}")

                render_citations(rr_citations)

                if rr_flags:
                    st.warning(f"Compliance flags: {rr_flags}")

                st.info(DISCLAIMER)

            except Exception as e:
                log.exception("Chat API call failed")
                st.error(f"API call failed: {e}")
                st.info("Make sure FastAPI is running: `python -m uvicorn finnie.api.app:app --reload --port 8000`")

    # store assistant response
    state.chat.append(ChatTurn(
        role="assistant",
        content=out or "(error)",
        citations=rr_citations,
        agent=rr_agent,
        routed_on=rr_routed
    ))


def portfolio_tab(state):
    st.subheader("Portfolio")

    st.write("This tab will become your portfolio workspace (holdings, allocations, performance).")

    holdings = state.portfolio.get("holdings", [])
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        symbol = st.text_input("Symbol", value="AAPL").strip().upper()

    with col2:
        shares = st.number_input("Shares", min_value=0.0, value=10.0, step=1.0)

    with col3:
        add = st.button("Add / Update")

    if add and symbol:
        # replace if exists
        updated = False
        for h in holdings:
            if h["symbol"] == symbol:
                h["shares"] = float(shares)
                updated = True
                break
        if not updated:
            holdings.append({"symbol": symbol, "shares": float(shares)})
        state.portfolio["holdings"] = holdings
        st.success(f"Saved: {symbol} = {shares} shares")

    st.divider()
    st.write("Current holdings:")
    st.table(holdings if holdings else [{"symbol": "-", "shares": "-"}])

    st.info("Next step: connect this tab to a Portfolio endpoint (holdings -> prices -> weights -> performance).")


def market_tab(state):
    st.subheader("Market")
    st.caption(f"API: {API_BASE}")

    st.write("Quick market view (routes through backend MarketAnalystAgent via /chat).")

    q = st.text_input("Market query", value="quick view on AAPL and MSFT")
    if st.button("Run market analysis"):
        with st.spinner("Fetching market data + news…"):
            try:
                res = call_chat_api(q)
                st.write(res.get("output", ""))
                st.caption(f"agent={res.get('agent_name','')} | routed_on={res.get('routed_on','')}")
                render_citations(res.get("citations", []))
                st.info(DISCLAIMER)
            except Exception as e:
                st.error(f"API call failed: {e}")


def main():
    state = get_state()

    st.title("Finnie 💹")
    st.caption("Multi-agent finance assistant (Education + Market + Compliance).")

    tab_chat, tab_portfolio, tab_market = st.tabs(["Chat", "Portfolio", "Market"])

    with tab_chat:
        chat_tab(state)

    with tab_portfolio:
        portfolio_tab(state)

    with tab_market:
        market_tab(state)

    st.divider()
    st.caption("Tip: Run tests with `python -m pytest -q`")


if __name__ == "__main__":
    main()
