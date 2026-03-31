"""
Data Loader module — collects stock data via yfinance, cleans with Pandas,
and computes metrics (daily return, 7-day MA, 52-week high/low, volatility score).
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from app.database import insert_companies, insert_stock_data, init_db

# ─── Company Master List ───────────────────────────────────────────────
COMPANIES = [
    {"symbol": "RELIANCE.NS",  "name": "Reliance Industries",   "sector": "Energy"},
    {"symbol": "TCS.NS",       "name": "Tata Consultancy",      "sector": "IT"},
    {"symbol": "INFY.NS",      "name": "Infosys",               "sector": "IT"},
    {"symbol": "HDFCBANK.NS",  "name": "HDFC Bank",             "sector": "Banking"},
    {"symbol": "ICICIBANK.NS", "name": "ICICI Bank",            "sector": "Banking"},
    {"symbol": "WIPRO.NS",     "name": "Wipro",                 "sector": "IT"},
    {"symbol": "BHARTIARTL.NS","name": "Bharti Airtel",         "sector": "Telecom"},
    {"symbol": "ITC.NS",       "name": "ITC Limited",           "sector": "FMCG"},
    {"symbol": "SBIN.NS",      "name": "State Bank of India",   "sector": "Banking"},
    {"symbol": "LT.NS",        "name": "Larsen & Toubro",       "sector": "Infrastructure"},
    {"symbol": "MARUTI.NS",    "name": "Maruti Suzuki",         "sector": "Automobile"},
    {"symbol": "AXISBANK.NS",  "name": "Axis Bank",             "sector": "Banking"},
    {"symbol": "SUNPHARMA.NS", "name": "Sun Pharma",            "sector": "Pharma"},
    {"symbol": "TATAMOTORS.NS","name": "Tata Motors",           "sector": "Automobile"},
    {"symbol": "HCLTECH.NS",   "name": "HCL Technologies",     "sector": "IT"},
]


def get_clean_symbol(symbol: str) -> str:
    """Remove .NS suffix for display purposes."""
    return symbol.replace(".NS", "")


def fetch_stock_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    """
    Fetch historical stock data from Yahoo Finance.
    Returns a cleaned DataFrame with OHLCV columns.
    """
    print(f"  📥 Fetching data for {symbol}...")
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)

        if df.empty:
            print(f"  ⚠️  No data returned for {symbol}")
            return pd.DataFrame()

        # Reset index to get Date as a column
        df = df.reset_index()

        # Keep only relevant columns
        df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]

        # Ensure Date is datetime
        df["Date"] = pd.to_datetime(df["Date"])

        # Remove timezone info if present
        if df["Date"].dt.tz is not None:
            df["Date"] = df["Date"].dt.tz_localize(None)

        # Sort by date
        df = df.sort_values("Date").reset_index(drop=True)

        return df

    except Exception as e:
        print(f"  ❌ Error fetching {symbol}: {e}")
        return pd.DataFrame()


def clean_and_enrich(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """
    Clean data and add calculated metrics:
    - Daily Return = (Close - Open) / Open
    - 7-day Moving Average on Close
    - 52-week High / Low (rolling 252 trading days)
    - Volatility Score (30-day rolling std of daily returns, normalized 0-100)
    """
    if df.empty:
        return df

    # ── Handle missing values ──
    # Forward-fill then back-fill for OHLCV
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = df[col].ffill().bfill()

    # Drop any remaining rows with NaN in critical columns
    df = df.dropna(subset=["Open", "High", "Low", "Close"])

    # ── Ensure correct types ──
    df["Open"] = df["Open"].astype(float)
    df["High"] = df["High"].astype(float)
    df["Low"] = df["Low"].astype(float)
    df["Close"] = df["Close"].astype(float)
    df["Volume"] = df["Volume"].astype(int)

    # ── Daily Return ──
    df["Daily_Return"] = ((df["Close"] - df["Open"]) / df["Open"]) * 100

    # ── 7-day Moving Average ──
    df["MA_7"] = df["Close"].rolling(window=7, min_periods=1).mean()

    # ── 52-week High / Low (252 trading days) ──
    df["High_52W"] = df["High"].rolling(window=252, min_periods=1).max()
    df["Low_52W"] = df["Low"].rolling(window=252, min_periods=1).min()

    # ── Volatility Score ──
    # Calculate day-over-day close returns
    close_returns = df["Close"].pct_change()
    # 30-day rolling std
    rolling_vol = close_returns.rolling(window=30, min_periods=5).std()
    # Annualize and normalize to 0-100 scale
    annualized_vol = rolling_vol * np.sqrt(252)
    # Clamp and scale: typical annualized vol ranges 0.1 to 1.0+
    vol_score = (annualized_vol.clip(0, 1.5) / 1.5) * 100
    df["Volatility_Score"] = vol_score.round(2)

    # Fill any NaN volatility with 0
    df["Volatility_Score"] = df["Volatility_Score"].fillna(0)

    # Add symbol
    df["Symbol"] = get_clean_symbol(symbol)

    # Round numeric columns
    for col in ["Open", "High", "Low", "Close", "Daily_Return", "MA_7", "High_52W", "Low_52W"]:
        df[col] = df[col].round(2)

    return df


def load_all_data():
    """
    Main function: fetches, cleans, and stores data for all companies.
    Called on app startup if database is empty.
    """
    print("\n🚀 Starting data collection...")
    print("=" * 50)

    # Initialize database
    init_db()

    # Insert companies
    companies_for_db = [
        {"symbol": get_clean_symbol(c["symbol"]), "name": c["name"], "sector": c["sector"]}
        for c in COMPANIES
    ]
    insert_companies(companies_for_db)
    print(f"✅ Inserted {len(companies_for_db)} companies\n")

    total_records = 0

    for company in COMPANIES:
        yf_symbol = company["symbol"]
        clean_sym = get_clean_symbol(yf_symbol)

        # Fetch raw data
        df = fetch_stock_data(yf_symbol, period="1y")

        if df.empty:
            continue

        # Clean and enrich
        df = clean_and_enrich(df, yf_symbol)

        # Convert to list of dicts for database insertion
        records = []
        for _, row in df.iterrows():
            records.append({
                "symbol": clean_sym,
                "date": row["Date"].strftime("%Y-%m-%d"),
                "open": row["Open"],
                "high": row["High"],
                "low": row["Low"],
                "close": row["Close"],
                "volume": row["Volume"],
                "daily_return": row["Daily_Return"],
                "ma_7": row["MA_7"],
                "high_52w": row["High_52W"],
                "low_52w": row["Low_52W"],
                "volatility_score": row["Volatility_Score"],
            })

        insert_stock_data(records)
        total_records += len(records)
        print(f"  ✅ {clean_sym}: {len(records)} records stored")

    print(f"\n{'=' * 50}")
    print(f"🎉 Data collection complete! Total records: {total_records}")
    print(f"{'=' * 50}\n")
