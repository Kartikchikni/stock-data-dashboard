# 📊 Stock Data Intelligence Dashboard

A comprehensive financial data platform that collects NSE stock data, processes it with advanced analytics, serves it through REST APIs, and visualizes insights through a stunning modern dashboard.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🌟 Features

### Data Collection & Processing
- **15 major NSE stocks** tracked (RELIANCE, TCS, INFY, HDFCBANK, etc.)
- **1 year of historical data** fetched via Yahoo Finance (`yfinance`)
- **Automated data cleaning** with Pandas (missing values, type conversion)
- **Calculated metrics:**
  - Daily Return = `(Close - Open) / Open × 100`
  - 7-Day Moving Average (rolling window)
  - 52-Week High/Low (rolling 252 trading days)
  - **Custom Volatility Score** — 30-day rolling std of returns, annualized & normalized (0-100)

### REST API (FastAPI)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/companies` | GET | List all available companies |
| `/api/data/{symbol}?days=30` | GET | Historical stock data (30/90/365 days) |
| `/api/summary/{symbol}` | GET | 52-week high, low, avg close, volatility |
| `/api/compare?symbol1=X&symbol2=Y` | GET | Compare two stocks with correlation |
| `/api/predict/{symbol}` | GET | 7-day AI price prediction |
| `/api/insights/gainers-losers` | GET | Top 5 gainers & losers |
| `/api/insights/most-volatile` | GET | Top 5 most volatile stocks |

📚 **Interactive Swagger docs** available at `/docs`

### Visualization Dashboard
- 🎨 **Premium dark-mode UI** with glassmorphism design
- 📈 **Interactive price charts** (Chart.js) with 7-day MA overlay
- 🧠 **AI prediction line** toggle (dashed purple line)
- ⚖️ **Stock comparison** with normalized % change chart + correlation
- 🚀 **Market insights** — Top Gainers, Losers, Most Volatile
- 🔍 **Searchable company sidebar** with sector badges
- 📱 **Fully responsive** (mobile-friendly)

### AI / ML Feature
- **Linear Regression** with polynomial features (scikit-learn)
- Predicts next **7 trading days** of closing prices
- Shows **model confidence** (R² score)
- Clamped to ±20% of current price for realism

### Performance Optimizations
- **In-memory TTL caching** (cachetools) — reduces DB queries
- **SQLite** with indexed queries for fast lookups
- **Auto-loads data** on first startup only

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Backend | FastAPI |
| Database | SQLite |
| Data Processing | Pandas, NumPy |
| ML | scikit-learn (Linear Regression) |
| Data Source | yfinance (Yahoo Finance) |
| Caching | cachetools (TTL) |
| Frontend | HTML5, CSS3, JavaScript |
| Charts | Chart.js 4 |
| Containerization | Docker |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+ installed
- pip (Python package manager)
- Internet connection (for initial data fetch)

### Setup

```bash
# 1. Clone / navigate to the project
cd "project for intern"

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate     # Windows
# source venv/bin/activate  # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
uvicorn app.main:app --reload --port 8000
```

### First Run
On the first startup, the app will:
1. Create the SQLite database (`data/stocks.db`)
2. Fetch 1 year of historical data for 15 NSE stocks via Yahoo Finance
3. Clean, enrich, and store the data
4. This takes approximately **1-2 minutes** (one-time only)

### Access
- **Dashboard**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🐳 Docker

```bash
# Build
docker build -t stock-dashboard .

# Run
docker run -p 8000:8000 stock-dashboard
```

---

## 📁 Project Structure

```
project for intern/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entry point
│   ├── database.py           # SQLite setup & queries
│   ├── data_loader.py        # yfinance data collection + Pandas
│   ├── schemas.py            # Pydantic response models
│   ├── routes/
│   │   ├── companies.py      # GET /companies
│   │   ├── stock_data.py     # GET /data/{symbol}
│   │   ├── summary.py        # GET /summary/{symbol}
│   │   ├── compare.py        # GET /compare
│   │   ├── prediction.py     # GET /predict/{symbol}
│   │   └── insights.py       # GET /insights/*
│   └── services/
│       ├── stock_service.py   # Business logic + caching
│       ├── prediction_service.py  # ML prediction (scikit-learn)
│       └── cache.py           # TTL cache layer
├── frontend/
│   ├── index.html             # Dashboard page
│   ├── css/styles.css         # Premium dark theme
│   └── js/
│       ├── api.js             # API client
│       ├── charts.js          # Chart.js rendering
│       └── app.js             # Main app logic
├── data/                      # SQLite DB (auto-created)
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## 📊 Data Insights & Custom Metrics

### Volatility Score (Custom Metric)
A custom indicator that measures stock risk on a 0-100 scale:
1. Calculate day-over-day close price returns
2. Compute 30-day rolling standard deviation
3. Annualize by multiplying with √252
4. Normalize to 0-100 scale (clamped at 1.5 annualized vol)

**Interpretation:**
- `0-20`: Low volatility (stable stocks like HDFC, ITC)
- `20-50`: Moderate volatility
- `50-80`: High volatility
- `80-100`: Very high volatility (risky)

### Correlation Analysis
When comparing two stocks, the Pearson correlation coefficient is calculated:
- `+1.0`: Perfect positive correlation (move together)
- `0.0`: No correlation
- `-1.0`: Perfect negative correlation (move opposite)

---

## 🔮 AI Prediction Model

**Algorithm:** Polynomial Linear Regression (degree 2)

**Features:**
- Day index (captures trend)
- 7-day Moving Average (captures momentum)

**Output:** Next 7 trading days predicted closing prices

**Confidence:** R² score converted to percentage (0-100%)

> ⚠️ This is a simplified model for educational/demonstration purposes.
> Real stock prediction requires far more sophisticated approaches.

---

## 🎨 Design Decisions

1. **Dark Mode First** — Professional financial dashboards use dark themes to reduce eye strain and highlight data
2. **Glassmorphism** — Modern blurred glass card effects for visual depth
3. **Micro-animations** — Fade-slide-up on cards, hover effects, spinner animations
4. **JetBrains Mono** — Monospace font for financial numbers (better readability)
5. **Sector Color Coding** — Each sector gets a unique color badge for quick scanning

---

## 📝 License

MIT License — feel free to use and modify.

---

Built with ❤️ for Jarnox Internship Assignment
