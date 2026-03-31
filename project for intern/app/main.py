"""
Stock Data Intelligence Dashboard — FastAPI Application Entry Point.

This is the main application file that:
- Configures the FastAPI app with CORS and static files
- Registers all API route handlers
- Loads stock data on first startup
- Serves the frontend dashboard
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from app.database import init_db, is_data_loaded
from app.data_loader import load_all_data
from app.routes import companies, stock_data, summary, compare, prediction, insights


# ─── Lifespan: runs on startup ─────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and load data on startup."""
    print("\n" + "=" * 60)
    print("  📊 Stock Data Intelligence Dashboard")
    print("  Starting up...")
    print("=" * 60)

    # Initialize database tables
    init_db()

    # Load data if database is empty
    if not is_data_loaded():
        print("\n📦 No data found. Loading stock data (this may take a minute)...")
        load_all_data()
    else:
        print("✅ Stock data already loaded.")

    print("\n🌐 Dashboard ready at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    print("=" * 60 + "\n")

    yield  # App runs here

    print("\n👋 Shutting down...")


# ─── Create FastAPI App ─────────────────────────────────────────────
app = FastAPI(
    title="Stock Data Intelligence Dashboard",
    description="""
## 📊 A comprehensive financial data platform

**Features:**
- Real-time NSE stock data for 15 major Indian companies
- 52-week summaries and performance metrics
- Stock comparison with correlation analysis
- AI-powered 7-day price predictions (Linear Regression)
- Market insights: Top Gainers, Losers, Most Volatile

**Custom Metrics:**
- **Volatility Score**: 30-day rolling standard deviation of returns, annualized and normalized to 0-100
- **Daily Return**: (Close - Open) / Open × 100
- **7-day Moving Average**: Rolling mean of closing prices

Built with FastAPI, yfinance, Pandas, scikit-learn, and Chart.js.
    """,
    version="1.0.0",
    lifespan=lifespan,
)


# ─── CORS Middleware ────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Register API Routes ───────────────────────────────────────────
app.include_router(companies.router, prefix="/api")
app.include_router(stock_data.router, prefix="/api")
app.include_router(summary.router, prefix="/api")
app.include_router(compare.router, prefix="/api")
app.include_router(prediction.router, prefix="/api")
app.include_router(insights.router, prefix="/api")


# ─── Serve Frontend Static Files ───────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")

# Mount static directories
if os.path.exists(os.path.join(FRONTEND_DIR, "css")):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
if os.path.exists(os.path.join(FRONTEND_DIR, "js")):
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the main dashboard HTML page."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. API available at /docs"}


# ─── Health Check ───────────────────────────────────────────────────
@app.get("/health", tags=["System"])
async def health_check():
    """Simple health check endpoint."""
    return {"status": "healthy", "service": "Stock Data Intelligence Dashboard"}
