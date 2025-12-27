from finnie.data_sources.yfinance_client import get_quote, get_history

print(get_quote("AAPL"))
df = get_history("AAPL", days=30)
print("rows:", len(df), "| cols:", list(df.columns))
    