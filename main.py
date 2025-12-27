from dotenv import load_dotenv
load_dotenv()   # make sure .env variables are loaded first

from finnie.orchestration.llm_utils import ask_llm

if __name__ == "__main__":
    ans = ask_llm("Give me a one-line definition of diversification in finance.",
                  system="You are a concise finance educator.")
    print(ans)
