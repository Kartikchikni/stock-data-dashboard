"""
Summary route — GET /summary/{symbol}
Returns 52-week high, low, average close, and current metrics.
"""

from fastapi import APIRouter, HTTPException
from app.schemas import SummaryResponse
from app.services.stock_service import fetch_summary, get_company_name

router = APIRouter(tags=["Summary"])


@router.get(
    "/summary/{symbol}",
    response_model=SummaryResponse,
    summary="Get stock summary",
    description="Returns 52-week high, low, average close, current price, latest daily return, and volatility score for a stock.",
)
async def get_summary(symbol: str):
    summary = fetch_summary(symbol)

    if not summary or summary.get("symbol") is None:
        raise HTTPException(
            status_code=404,
            detail=f"No summary data found for symbol '{symbol.upper()}'.",
        )

    company_name = get_company_name(symbol)

    return SummaryResponse(
        symbol=symbol.upper(),
        company_name=company_name,
        high_52w=summary.get("high_52w"),
        low_52w=summary.get("low_52w"),
        avg_close=summary.get("avg_close"),
        current_price=summary.get("current_price"),
        latest_daily_return=summary.get("latest_daily_return"),
        volatility=summary.get("volatility"),
    )
