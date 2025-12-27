from __future__ import annotations

from fastmcp import FastMCP, Context
from finnie.orchestration.router import Router
from finnie.utils.logger import log
from time import perf_counter

mcp = FastMCP(
    name="finnie-mcp",
    version="1.0.0"
)

router = Router()

@mcp.tool()
def query_finnie(prompt: str, ctx: Context | None = None) -> str:
    t0 = perf_counter()
    log.info(f"[MCP] Received prompt: {prompt}")
    rr = router.route(prompt)
    dt = perf_counter() - t0
    log.info(f"[MCP] Completed via {rr.agent_name} in {dt:.2f}s")
    return f"[{rr.agent_name}] {rr.output}"

# (Optional) expose specific agents as separate tools, if you want:
# from finnie.agents.market_agent import MarketAnalystAgent
# from finnie.agents.education_agent import EducatorAgent
# market = MarketAnalystAgent()
# educator = EducatorAgent()
#
# @mcp.tool()
# def market_view(prompt: str, ctx: Context | None = None) -> str:
#     res = market.handle(prompt)
#     return f"[{market.name}] {res.content}"
#
# @mcp.tool()
# def educate(prompt: str, ctx: Context | None = None) -> str:
#     res = educator.handle(prompt)
#     return f"[{educator.name}] {res.content}"

if __name__ == "__main__":
    # Starts an MCP stdio server (Ctrl+C to stop)
    mcp.run()
