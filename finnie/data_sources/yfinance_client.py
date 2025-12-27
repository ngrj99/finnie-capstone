from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from time import perf_counter

import pandas as pd
import yfinance as yf
try:
    import pandas_datareader.data as web
except ModuleNotFoundError:
    web = None

from finnie.utils.logger import log

# Quiet yfinance noise (optional)
logging.getLogger("yfinance").setLevel(logging.ERROR)

# ---------- STQ (Stooq) helpers ----------
def _stooq_history(symbol: str, period_days: int = 30) -> pd.DataFrame:
    if web is None:
        return pd.DataFrame()
    t0 = perf_counter()
    try:
        df = web.DataReader(symbol.upper(), "stooq")
        if isinstance(df, pd.DataFrame) and not df.empty:
            df = df.sort_index()
            if period_days:
                df = df.iloc[-period_days:]
            log.debug(f"[DataSource] Stooq OK: {symbol} ({len(df)} rows) in {perf_counter()-t0:.2f}s")
            return df.reset_index().rename(columns={"Date": "Date"})
        log.debug(f"[DataSource] Stooq empty: {symbol} in {perf_counter()-t0:.2f}s")
    except Exception as e:
        log.debug(f"[DataSource] Stooq error for {symbol}: {e} ({perf_counter()-t0:.2f}s)")
    return pd.DataFrame()

# ---------- YF (Yahoo) helpers with retry ----------
def _yahoo_history(symbol: str, period: str = "1mo", interval: str = "1d") -> pd.DataFrame:
    last_exc: Optional[Exception] = None
    for attempt in range(3):
        t0 = perf_counter()
        try:
            df = yf.download(
                symbol,
                period=period,
                interval=interval,
                progress=False,
                threads=False,
                auto_adjust=True,
            )
            if isinstance(df, pd.DataFrame) and not df.empty:
                log.debug(f"[DataSource] Yahoo OK: {symbol} (try {attempt+1}) in {perf_counter()-t0:.2f}s")
                return df.reset_index()
            log.debug(f"[DataSource] Yahoo empty: {symbol} (try {attempt+1}) in {perf_counter()-t0:.2f}s")
        except Exception as e:
            last_exc = e
            log.debug(f"[DataSource] Yahoo error: {symbol} (try {attempt+1}) {e} in {perf_counter()-t0:.2f}s")
        time.sleep(1.2 * (attempt + 1))

    try:
        t1 = perf_counter()
        df = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=True)
        if isinstance(df, pd.DataFrame) and not df.empty:
            log.debug(f"[DataSource] Yahoo Ticker OK: {symbol} in {perf_counter()-t1:.2f}s")
            return df.reset_index()
        log.debug(f"[DataSource] Yahoo Ticker empty: {symbol} in {perf_counter()-t1:.2f}s")
    except Exception as e:
        last_exc = e
        log.debug(f"[DataSource] Yahoo Ticker error: {symbol}: {e}")

    if last_exc:
        log.warning(f"[DataSource] Yahoo failed for {symbol}: {last_exc}")
    return pd.DataFrame()

# ---------- Public API ----------
_PERIOD_TO_DAYS = {
    "5d": 5, "1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730
}

def get_history(
    symbol: str,
    *,
    days: int | None = None,
    period: str | None = None,
    interval: str | None = None
) -> pd.DataFrame:
    sym = symbol.upper()
    log.info(f"[DataSource] get_history({sym}) days={days} period={period} interval={interval}")

    stooq_days = None
    if days is not None:
        stooq_days = max(int(days), 1)
    elif period in _PERIOD_TO_DAYS:
        stooq_days = _PERIOD_TO_DAYS[period]

    if stooq_days:
        df = _stooq_history(sym, period_days=stooq_days)
        if not df.empty:
            return df

    if period is None:
        period = "1mo"
    if interval is None:
        interval = "1d"
    return _yahoo_history(sym, period=period, interval=interval)

def get_quote(symbol: str) -> Dict[str, Any]:
    df = get_history(symbol, days=5)
    if not df.empty and "Close" in df.columns:
        last_close = float(df["Close"].iloc[-1])
        payload = {
            "symbol": symbol.upper(),
            "last": last_close,
            "currency": "USD",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "source": "history_close",
        }
        log.info(f"[DataSource] Quote({symbol}) = {payload['last']}")
        return payload
    log.warning(f"[DataSource] Quote({symbol}) missing.")
    return {"symbol": symbol.upper(), "error": "No price data available"}
