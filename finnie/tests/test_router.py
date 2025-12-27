from __future__ import annotations
from dotenv import load_dotenv; load_dotenv()
from finnie.orchestration.router import Router

if __name__ == "__main__":
    r = Router()

    rr = r.route("Explain diversification in two sentences.")
    print("Education route:", rr.agent_name, rr.routed_on)
    print(rr.output[:140], "...\n")

    rr = r.route("Give me a quick view on AAPL and MSFT.")
    print("Market route:", rr.agent_name, rr.routed_on)
    print(rr.output[:140], "...\n")
