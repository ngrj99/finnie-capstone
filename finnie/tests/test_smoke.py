from unittest.mock import patch

from finnie.agents.market_agent import MarketAnalystAgent
from finnie.agents.education_agent import EducatorAgent

def test_educator_runs():
    a = EducatorAgent()
    r = a.handle("What is diversification?")
    assert isinstance(r.content, str)
    assert len(r.content) > 20
    assert isinstance(r.citations, list)

@patch("finnie.agents.market_agent.serp_news_search", return_value=[])
def test_market_runs_without_serp(_mock_serp):
    a = MarketAnalystAgent()
    r = a.handle("quick view on AAPL")
    assert isinstance(r.content, str)
    assert "AAPL" in r.content or "SPY" in r.content
