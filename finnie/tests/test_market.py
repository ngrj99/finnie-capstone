from dotenv import load_dotenv; load_dotenv()
from finnie.agents.market_agent import MarketAnalystAgent

if __name__ == "__main__":
    agent = MarketAnalystAgent()
    # This sentence includes normal words and two real tickers;
    # the agent should only analyze AAPL and MSFT now.
    res = agent.handle("Give me a quick view on AAPL and MSFT.")
    print("Agent:", res.role)
    print(res.content)
    print("Citations:", res.citations)
