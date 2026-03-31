"""
Compare route — GET /compare?symbol1=X&symbol2=Y
Compares two stocks' performance with correlation analysis.
"""

from fastapi import APIRouter, HTTPException, Query
from app.schemas import ComparisonResponse, ComparisonStock, StockDataPoint
from app.services.stock_service import fetch_comparison, get_company_name

router = APIRouter(tags=["Compare"])


@router.get(
    "/compare",
    response_model=ComparisonResponse,
    summary="Compare two stocks",
    description="Compare two stocks' performance over a period. Returns normalized price data, correlation coefficient, and performance metrics.",
)
async def compare_stocks(
    symbol1: str = Query(..., description="First stock symbol (e.g., INFY)"),
    symbol2: str = Query(..., description="Second stock symbol (e.g., TCS)"),
    days: int = Query(default=90, ge=1, le=365, description="Comparison period in days"),
):
    if symbol1.upper() == symbol2.upper():
        raise HTTPException(
            status_code=400,
            detail="Please provide two different stock symbols for comparison.",
        )

    result = fetch_comparison(symbol1, symbol2, days)

    if not result["data1"]:
        raise HTTPException(status_code=404, detail=f"No data found for symbol '{symbol1.upper()}'.")
    if not result["data2"]:
        raise HTTPException(status_code=404, detail=f"No data found for symbol '{symbol2.upper()}'.")

    name1 = get_company_name(symbol1)
    name2 = get_company_name(symbol2)

    return ComparisonResponse(
        symbol1=ComparisonStock(
            symbol=symbol1.upper(),
            company_name=name1,
            current_price=result["data1"][-1]["close"] if result["data1"] else None,
            period_return=result["period_return1"],
            avg_daily_return=result["avg_daily_return1"],
            volatility=result["volatility1"],
            data=[StockDataPoint(**d) for d in result["data1"]],
        ),
        symbol2=ComparisonStock(
            symbol=symbol2.upper(),
            company_name=name2,
            current_price=result["data2"][-1]["close"] if result["data2"] else None,
            period_return=result["period_return2"],
            avg_daily_return=result["avg_daily_return2"],
            volatility=result["volatility2"],
            data=[StockDataPoint(**d) for d in result["data2"]],
        ),
        correlation=result["correlation"],
        period_days=days,
    )
