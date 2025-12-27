from __future__ import annotations
from dotenv import load_dotenv
load_dotenv()  # expose OPENAI_API_KEY to all modules

from finnie.rag.ingestion import build_or_refresh_index
from finnie.orchestration.router import Router

def main():
    # make sure our tiny finance KB is there
    try:
        n = build_or_refresh_index()
        print(f"Indexed {n} KB chunks.")
    except Exception as e:
        print("RAG index build warning:", e)

    router = Router()
    print("\nFinnie is ready. Type 'exit' to quit.\n")
    while True:
        msg = input("You: ").strip()
        if msg.lower() in {"exit", "quit"}:
            break
        rr = router.route(msg)
        print(f"\n[{rr.agent_name} via {rr.routed_on}]")
        print(rr.output)
        print()

if __name__ == "__main__":
    main()
