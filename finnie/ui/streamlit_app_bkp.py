from __future__ import annotations

import streamlit as st
from finnie.ui.state import get_state, ChatTurn
from finnie.orchestration.router import Router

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

router = Router()

DISCLAIMER = "This app is for educational purposes only and does not constitute financial advice."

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

    # route -> agent -> compliance -> output
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            rr = router.route(prompt)
            out = rr.output  # already compliance-guarded in your router
            st.write(out)
            st.caption(f"agent={rr.agent_name} | routed_on={rr.routed_on}")

            # Router currently returns only output string.
            # If you want citations in UI, we’ll upgrade router to return them too.
            # For now: show disclaimer here too.
            st.info(DISCLAIMER)

    # store assistant response
    state.chat.append(ChatTurn(
        role="assistant",
        content=out,
        citations=[],          # next step: wire citations through router
        agent=rr.agent_name,
        routed_on=rr.routed_on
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

    st.info("Next step: connect this tab to the PortfolioAgent + market pricing to compute value, weights, and changes.")

def market_tab(state):
    st.subheader("Market")

    st.write("Quick market view (uses MarketAnalystAgent logic via Router keywords/symbol detection).")

    q = st.text_input("Market query", value="quick view on AAPL and MSFT")
    if st.button("Run market analysis"):
        with st.spinner("Fetching market data + news…"):
            rr = router.route(q)
            st.write(rr.output)
            st.caption(f"agent={rr.agent_name} | routed_on={rr.routed_on}")
            st.info(DISCLAIMER)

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
