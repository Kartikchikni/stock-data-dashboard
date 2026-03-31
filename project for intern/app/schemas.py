"""
Pydantic schemas for API response models.
Provides type safety and automatic Swagger documentation.
"""

from pydantic import BaseModel
from typing import Optional


class CompanySchema(BaseModel):
    """Single company info."""
    symbol: str
    name: str
    sector: str


class CompanyListResponse(BaseModel):
    """Response model for /companies endpoint."""
    count: int
    companies: list[CompanySchema]


class StockDataPoint(BaseModel):
    """Single day of stock data."""
    symbol: str
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    daily_return: float
    ma_7: Optional[float] = None
    high_52w: Optional[float] = None
    low_52w: Optional[float] = None
    volatility_score: Optional[float] = None


class StockDataResponse(BaseModel):
    """Response model for /data/{symbol} endpoint."""
    symbol: str
    days: int
    count: int
    data: list[StockDataPoint]


class SummaryResponse(BaseModel):
    """Response model for /summary/{symbol} endpoint."""
    symbol: str
    company_name: str
    high_52w: Optional[float]
    low_52w: Optional[float]
    avg_close: Optional[float]
    current_price: Optional[float]
    latest_daily_return: Optional[float]
    volatility: Optional[float]


class ComparisonStock(BaseModel):
    """Comparison data for a single stock."""
    symbol: str
    company_name: str
    current_price: Optional[float]
    period_return: Optional[float]
    avg_daily_return: Optional[float]
    volatility: Optional[float]
    data: list[StockDataPoint]


class ComparisonResponse(BaseModel):
    """Response model for /compare endpoint."""
    symbol1: ComparisonStock
    symbol2: ComparisonStock
    correlation: Optional[float]
    period_days: int


class PredictionPoint(BaseModel):
    """Single predicted data point."""
    date: str
    predicted_close: float


class PredictionResponse(BaseModel):
    """Response model for /predict/{symbol} endpoint."""
    symbol: str
    company_name: str
    current_price: float
    predictions: list[PredictionPoint]
    model_confidence: float


class GainerLoser(BaseModel):
    """Single gainer/loser entry."""
    symbol: str
    name: str
    sector: str
    close: float
    daily_return: float
    volatility_score: Optional[float]


class InsightsResponse(BaseModel):
    """Response model for /insights/gainers-losers endpoint."""
    top_gainers: list[GainerLoser]
    top_losers: list[GainerLoser]


class VolatileStock(BaseModel):
    """Single volatile stock entry."""
    symbol: str
    name: str
    sector: str
    close: float
    volatility_score: float


class VolatilityResponse(BaseModel):
    """Response model for /insights/most-volatile endpoint."""
    most_volatile: list[VolatileStock]
