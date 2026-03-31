"""
Prediction route — GET /predict/{symbol}
Returns 7-day price prediction using Linear Regression.
"""

from fastapi import APIRouter, HTTPException
from app.schemas import PredictionResponse, PredictionPoint
from app.services.prediction_service import predict_prices
from app.services.stock_service import get_company_name

router = APIRouter(tags=["Prediction (AI)"])


@router.get(
    "/predict/{symbol}",
    response_model=PredictionResponse,
    summary="Predict future prices",
    description="Uses a Linear Regression model to predict the next 7 days of closing prices. Returns predicted values and model confidence (R² score).",
)
async def get_prediction(symbol: str):
    result = predict_prices(symbol)

    if not result["predictions"]:
        raise HTTPException(
            status_code=404,
            detail=f"Not enough data to generate predictions for '{symbol.upper()}'.",
        )

    company_name = get_company_name(symbol)

    return PredictionResponse(
        symbol=symbol.upper(),
        company_name=company_name,
        current_price=result["current_price"],
        predictions=[PredictionPoint(**p) for p in result["predictions"]],
        model_confidence=result["confidence"],
    )
