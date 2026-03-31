"""
Stock Data route — GET /data/{symbol}
Returns historical stock data for a given symbol.
"""

from fastapi import APIRouter, HTTPException, Query
from app.schemas import StockDataResponse, StockDataPoint
from app.services.stock_service import fetch_stock_data, get_company_name

router = APIRouter(tags=["Stock Data"])


@router.get(
    "/data/{symbol}",
    response_model=StockDataResponse,
    summary="Get stock data",
    description="Returns historical stock data for a company. Default is last 30 days. Use the `days` query parameter to change (30, 90, 365).",
)
async def get_stock_data(
    symbol: str,
    days: int = Query(default=30, ge=1, le=365, description="Number of days of data to return"),
):
    data = fetch_stock_data(symbol, days)

    if not data:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for symbol '{symbol.upper()}'. Use /companies to see available symbols.",
        )

    return StockDataResponse(
        symbol=symbol.upper(),
        days=days,
        count=len(data),
        data=[StockDataPoint(**d) for d in data],
    )
