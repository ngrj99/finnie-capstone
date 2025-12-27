from dotenv import load_dotenv; load_dotenv()
from finnie.rag.ingestion import build_or_refresh_index
from finnie.agents.education_agent import EducatorAgent

build_or_refresh_index()
agent = EducatorAgent()
res = agent.handle("Explain dollar-cost averaging in one or two sentences.")
print("Agent:", res.role)
print(res.content)
print("Citations:", res.citations[:1])
