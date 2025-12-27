

# Finnie 💹  
**Multi-Agent AI Financial Assistant (Capstone Project)**

Finnie is a multi-agent, AI-powered financial assistant built using **Agentic AI principles**.  
It combines **retrieval-augmented generation (RAG)**, **live market data**, **real-time financial news**, and **compliance safeguards** to deliver responsible, educational financial insights.

⚠️ **Disclaimer:**  
This application is for educational purposes only and does not constitute financial or investment advice.

---

## 🚀 Overview

Finnie demonstrates how modern **agentic AI systems** can be designed using:
- Specialized agents with clear responsibilities
- A central router for intelligent orchestration
- External tools (market data, news APIs)
- Knowledge retrieval via vector databases
- Compliance and safety layers

The system routes each user query to the most appropriate agent (Education, Market Analysis, or Compliance) and returns a concise, well-structured response.

---

## 🧠 Agent Architecture

### 1️⃣ Router
- Inspects user input
- Determines intent (education vs market vs compliance)
- Dispatches requests to the appropriate agent

### 2️⃣ Educator Agent
- Answers conceptual finance questions
- Uses **Retrieval-Augmented Generation (RAG)** over curated finance knowledge
- Provides citations from retrieved sources

### 3️⃣ Market Analyst Agent
- Extracts stock symbols from queries
- Fetches **live market prices** (yFinance)
- Computes recent performance metrics
- Pulls **real-time financial news** via SERP API
- Summarizes key market themes

### 4️⃣ Compliance Agent
- Ensures safety and neutrality
- Enforces disclaimers
- Prevents personalized financial advice

---

## 🧩 System Architecture

User
│
▼
Streamlit UI ───────────┐
│ │
▼ ▼
FastAPI Backend Router
│
┌────────────────┼────────────────┐
▼ ▼ ▼
Educator Agent Market Analyst Compliance Agent
│ │
▼ ▼
ChromaDB yFinance + SERP
(Vector Store) (Live Tools)


---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **LLM:** OpenAI API
- **Agent Framework:** Custom agent + router pattern
- **Vector Store:** ChromaDB
- **Embeddings:** OpenAI embeddings
- **Market Data:** yFinance
- **News Search:** SERP API (Google News)
- **Backend API:** FastAPI
- **UI:** Streamlit
- **Testing:** Pytest
- **Logging:** Python logging module

---

## 📁 Project Structure



finnie/
├── agents/
│ ├── education_agent.py
│ ├── market_agent.py
│ └── compliance_agent.py
│
├── orchestration/
│ ├── router.py
│ ├── llm_utils.py
│ └── news_summarizer.py
│
├── rag/
│ ├── ingestion.py
│ ├── retriever.py
│ └── vector_store.py
│
├── data_sources/
│ ├── yfinance_client.py
│ ├── news_client.py
│ └── wiki_client.py
│
├── api/
│ └── app.py
│
├── ui/
│ ├── streamlit_app.py
│ └── state.py
│
├── utils/
│ └── logger.py
│
├── tests/
│ ├── test_data.py
│ ├── test_educator.py
│ ├── test_market.py
│ ├── test_router.py
│ ├── test_rag.py
│ └── test_smoke.py
│
├── README.md
├── requirements.txt
└── pytest.ini


---

## ⚙️ Setup Instructions

### 1️⃣ Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate

2️⃣ Install Dependencies
pip install -r requirements.txt

3️⃣ Environment Variables
export OPENAI_API_KEY=your_openai_key
export SERPAPI_API_KEY=your_serpapi_key

▶️ Running the Application
Run Streamlit UI
export PYTHONPATH=$(pwd)
streamlit run finnie/ui/streamlit_app.py


Access at:
👉 http://localhost:8501

Run FastAPI Backend
python -m uvicorn finnie.api.app:app --reload --port 8000


API docs available at:
👉 http://127.0.0.1:8000/docs

🧪 Running Tests

All tests are implemented using pytest.

python -m pytest -q


✔ All tests pass successfully.

✨ Key Features

Multi-agent architecture with intelligent routing

Retrieval-Augmented Generation (RAG)

Live market analysis with price computation

Real-time financial news summarization

Compliance-aware responses

Modular and extensible design

Full test coverage and logging

🔮 Future Enhancements

Portfolio analytics agent

User authentication

Persistent user portfolios

Mobile (Android / iOS) application

Advanced financial risk modeling

Caching and performance optimizations

📌 Conclusion

Finnie demonstrates a production-style agentic AI system that integrates LLMs, retrieval systems, live tools, and compliance safeguards.
The project showcases practical skills in AI system design, software engineering, and responsible AI deployment.

Author:
Nagaraju Gajula
Capstone Project – Agentic AI



