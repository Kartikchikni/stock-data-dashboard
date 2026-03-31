"""
Insights routes — market-wide analytics.
GET /insights/gainers-losers — top 5 gainers and losers
GET /insights/most-volatile — top 5 most volatile stocks
"""

from fastapi import APIRouter
from app.schemas import (
    InsightsResponse, GainerLoser,
    VolatilityResponse, VolatileStock,
)
from app.services.stock_service import fetch_gainers_losers, fetch_most_volatile

router = APIRouter(tags=["Market Insights"])


@router.get(
    "/insights/gainers-losers",
    response_model=InsightsResponse,
    summary="Top Gainers and Losers",
    description="Returns the top 5 daily gainers and top 5 daily losers based on the latest daily return.",
)
async def get_gainers_losers():
    result = fetch_gainers_losers()

    return InsightsResponse(
        top_gainers=[
            GainerLoser(
                symbol=g["symbol"],
                name=g["name"],
                sector=g["sector"],
                close=g["close"],
                daily_return=round(g["daily_return"], 2),
                volatility_score=g.get("volatility_score"),
            )
            for g in result["top_gainers"]
        ],
        top_losers=[
            GainerLoser(
                symbol=g["symbol"],
                name=g["name"],
                sector=g["sector"],
                close=g["close"],
                daily_return=round(g["daily_return"], 2),
                volatility_score=g.get("volatility_score"),
            )
            for g in result["top_losers"]
        ],
    )


@router.get(
    "/insights/most-volatile",
    response_model=VolatilityResponse,
    summary="Most Volatile Stocks",
    description="Returns the top 5 most volatile stocks based on the custom volatility score (30-day rolling std of returns, annualized and normalized 0-100).",
)
async def get_most_volatile():
    volatile = fetch_most_volatile()

    return VolatilityResponse(
        most_volatile=[
            VolatileStock(
                symbol=v["symbol"],
                name=v["name"],
                sector=v["sector"],
                close=v["close"],
                volatility_score=round(v["volatility_score"], 2),
            )
            for v in volatile
        ]
    )
