"""
Database module for Stock Data Intelligence Dashboard.
Handles SQLite connection setup, table creation, and helper queries.
"""

import sqlite3
import os
from contextlib import contextmanager

# Database path
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "stocks.db")


def get_db_path():
    """Return the database file path, creating the directory if needed."""
    os.makedirs(DB_DIR, exist_ok=True)
    return DB_PATH


@contextmanager
def get_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create tables if they don't exist."""
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                symbol TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                sector TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                daily_return REAL,
                ma_7 REAL,
                high_52w REAL,
                low_52w REAL,
                volatility_score REAL,
                UNIQUE(symbol, date),
                FOREIGN KEY (symbol) REFERENCES companies(symbol)
            )
        """)

        # Create indexes for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_stock_symbol_date 
            ON stock_data(symbol, date)
        """)

        conn.commit()
    print("✅ Database initialized successfully.")


def insert_companies(companies: list[dict]):
    """Insert or replace company records."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT OR REPLACE INTO companies (symbol, name, sector) VALUES (?, ?, ?)",
            [(c["symbol"], c["name"], c["sector"]) for c in companies]
        )
        conn.commit()


def insert_stock_data(records: list[dict]):
    """Insert or replace stock data records."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany(
            """INSERT OR REPLACE INTO stock_data 
            (symbol, date, open, high, low, close, volume, 
             daily_return, ma_7, high_52w, low_52w, volatility_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [(
                r["symbol"], r["date"], r["open"], r["high"], r["low"],
                r["close"], r["volume"], r["daily_return"], r["ma_7"],
                r["high_52w"], r["low_52w"], r["volatility_score"]
            ) for r in records]
        )
        conn.commit()


def get_all_companies():
    """Return all companies."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT symbol, name, sector FROM companies ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]


def get_stock_data(symbol: str, days: int = 30):
    """Return stock data for a symbol, limited to N most recent days."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT * FROM stock_data 
            WHERE symbol = ? 
            ORDER BY date DESC 
            LIMIT ?""",
            (symbol.upper(), days)
        )
        rows = [dict(row) for row in cursor.fetchall()]
        rows.reverse()  # Return in chronological order
        return rows


def get_summary(symbol: str):
    """Return 52-week summary for a symbol."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT 
                symbol,
                MAX(high) as high_52w,
                MIN(low) as low_52w,
                AVG(close) as avg_close,
                (SELECT close FROM stock_data WHERE symbol = ? ORDER BY date DESC LIMIT 1) as current_price,
                (SELECT daily_return FROM stock_data WHERE symbol = ? ORDER BY date DESC LIMIT 1) as latest_daily_return,
                (SELECT volatility_score FROM stock_data WHERE symbol = ? ORDER BY date DESC LIMIT 1) as volatility
            FROM stock_data 
            WHERE symbol = ? 
            AND date >= date('now', '-365 days')""",
            (symbol.upper(), symbol.upper(), symbol.upper(), symbol.upper())
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None


def get_comparison_data(symbol1: str, symbol2: str, days: int = 90):
    """Return stock data for two symbols for comparison."""
    data1 = get_stock_data(symbol1, days)
    data2 = get_stock_data(symbol2, days)
    return data1, data2


def get_latest_data_for_all():
    """Return the latest record for each company (for gainers/losers)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sd.*, c.name, c.sector
            FROM stock_data sd
            JOIN companies c ON sd.symbol = c.symbol
            WHERE sd.date = (
                SELECT MAX(date) FROM stock_data WHERE symbol = sd.symbol
            )
            ORDER BY sd.daily_return DESC
        """)
        return [dict(row) for row in cursor.fetchall()]


def is_data_loaded():
    """Check if stock data exists in the database."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM stock_data")
        row = cursor.fetchone()
        return row["count"] > 0
