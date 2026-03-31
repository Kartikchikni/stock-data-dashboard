"""
Stock Service — business logic layer for stock data queries.
Sits between routes and database, adding caching and data transformation.
"""

from app.database import (
    get_all_companies,
    get_stock_data,
    get_summary,
    get_comparison_data,
    get_latest_data_for_all,
)
from app.services.cache import get_cached, set_cached
import numpy as np


def list_companies() -> list[dict]:
    """Return all companies, with caching."""
    cached = get_cached("companies", "all")
    if cached is not None:
        return cached

    companies = get_all_companies()
    set_cached("companies", companies, "all")
    return companies


def get_company_name(symbol: str) -> str:
    """Look up company name by symbol."""
    companies = list_companies()
    for c in companies:
        if c["symbol"].upper() == symbol.upper():
            return c["name"]
    return symbol


def fetch_stock_data(symbol: str, days: int = 30) -> list[dict]:
    """Return stock data with caching."""
    cache_key = f"{symbol.upper()}_{days}"
    cached = get_cached("stock_data", cache_key)
    if cached is not None:
        return cached

    data = get_stock_data(symbol, days)
    set_cached("stock_data", data, cache_key)
    return data


def fetch_summary(symbol: str) -> dict | None:
    """Return stock summary with caching."""
    cached = get_cached("summary", symbol.upper())
    if cached is not None:
        return cached

    summary = get_summary(symbol)
    if summary:
        # Round values
        for key in ["high_52w", "low_52w", "avg_close", "current_price", "latest_daily_return", "volatility"]:
            if summary.get(key) is not None:
                summary[key] = round(summary[key], 2)
        set_cached("summary", summary, symbol.upper())
    return summary


def fetch_comparison(symbol1: str, symbol2: str, days: int = 90) -> dict:
    """Compare two stocks with correlation analysis."""
    data1, data2 = get_comparison_data(symbol1, symbol2, days)

    # Calculate correlation between closing prices
    correlation = None
    if data1 and data2:
        closes1 = [d["close"] for d in data1 if d["close"] is not None]
        closes2 = [d["close"] for d in data2 if d["close"] is not None]
        min_len = min(len(closes1), len(closes2))
        if min_len > 2:
            corr_matrix = np.corrcoef(closes1[:min_len], closes2[:min_len])
            correlation = round(float(corr_matrix[0, 1]), 4)

    # Calculate period returns
    def calc_period_return(data):
        if len(data) >= 2:
            first_close = data[0]["close"]
            last_close = data[-1]["close"]
            if first_close and first_close != 0:
                return round(((last_close - first_close) / first_close) * 100, 2)
        return None

    def calc_avg_daily_return(data):
        returns = [d["daily_return"] for d in data if d.get("daily_return") is not None]
        if returns:
            return round(sum(returns) / len(returns), 4)
        return None

    def get_latest_volatility(data):
        if data:
            return data[-1].get("volatility_score")
        return None

    return {
        "data1": data1,
        "data2": data2,
        "correlation": correlation,
        "period_return1": calc_period_return(data1),
        "period_return2": calc_period_return(data2),
        "avg_daily_return1": calc_avg_daily_return(data1),
        "avg_daily_return2": calc_avg_daily_return(data2),
        "volatility1": get_latest_volatility(data1),
        "volatility2": get_latest_volatility(data2),
    }


def fetch_gainers_losers() -> dict:
    """Return top 5 gainers and bottom 5 losers."""
    cached = get_cached("insights", "gainers_losers")
    if cached is not None:
        return cached

    all_latest = get_latest_data_for_all()

    # Filter out entries with no daily return
    valid = [d for d in all_latest if d.get("daily_return") is not None]

    # Already sorted by daily_return DESC from query
    top_gainers = valid[:5]
    top_losers = list(reversed(valid[-5:])) if len(valid) >= 5 else list(reversed(valid))

    result = {
        "top_gainers": top_gainers,
        "top_losers": top_losers,
    }
    set_cached("insights", result, "gainers_losers")
    return result


def fetch_most_volatile() -> list[dict]:
    """Return top 5 most volatile stocks."""
    cached = get_cached("insights", "most_volatile")
    if cached is not None:
        return cached

    all_latest = get_latest_data_for_all()
    valid = [d for d in all_latest if d.get("volatility_score") is not None]
    # Sort by volatility descending
    valid.sort(key=lambda x: x["volatility_score"], reverse=True)

    result = valid[:5]
    set_cached("insights", result, "most_volatile")
    return result
