"""
Prediction Service — simple Linear Regression model for 7-day price prediction.
Uses scikit-learn for the ML component.
"""

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from datetime import datetime, timedelta
from app.database import get_stock_data
from app.services.cache import get_cached, set_cached


def predict_prices(symbol: str, forecast_days: int = 7) -> dict:
    """
    Predict next N days of closing prices using Linear Regression.
    
    Features used:
    - Day index (trend)
    - 7-day MA trend
    
    Returns predicted prices and model confidence (R² score).
    """
    cached = get_cached("prediction", f"{symbol.upper()}_{forecast_days}")
    if cached is not None:
        return cached

    # Get 90 days of historical data for training
    data = get_stock_data(symbol, 90)

    if len(data) < 20:
        return {
            "predictions": [],
            "confidence": 0.0,
            "current_price": 0.0,
        }

    # Prepare features
    closes = np.array([d["close"] for d in data if d["close"] is not None])
    ma_7s = np.array([d["ma_7"] if d["ma_7"] is not None else d["close"] for d in data])

    n = len(closes)
    days = np.arange(n)

    # Feature matrix: [day_index, ma_7]
    X = np.column_stack([days, ma_7s[:n]])

    # Use polynomial features for slightly better fit
    poly = PolynomialFeatures(degree=2, include_bias=False)
    X_poly = poly.fit_transform(X)

    y = closes

    # Train model
    model = LinearRegression()
    model.fit(X_poly, y)

    # R² score as "confidence"
    r2_score = model.score(X_poly, y)
    confidence = max(0, min(round(r2_score * 100, 1), 100))

    # Predict future days
    last_date_str = data[-1]["date"]
    last_date = datetime.strptime(last_date_str, "%Y-%m-%d")
    current_price = float(closes[-1])
    last_ma = float(ma_7s[-1])

    predictions = []
    for i in range(1, forecast_days + 1):
        future_day = n + i
        # Extrapolate MA_7 with slight decay toward last known value
        future_ma = last_ma + (closes[-1] - closes[-7] if len(closes) >= 7 else 0) * (i / forecast_days) * 0.3

        X_future = np.array([[future_day, future_ma]])
        X_future_poly = poly.transform(X_future)
        predicted_price = float(model.predict(X_future_poly)[0])

        # Clamp prediction to reasonable range (±20% from current)
        predicted_price = max(current_price * 0.8, min(predicted_price, current_price * 1.2))

        pred_date = last_date + timedelta(days=i)
        # Skip weekends
        while pred_date.weekday() >= 5:
            pred_date += timedelta(days=1)

        predictions.append({
            "date": pred_date.strftime("%Y-%m-%d"),
            "predicted_close": round(predicted_price, 2),
        })

    result = {
        "predictions": predictions,
        "confidence": confidence,
        "current_price": current_price,
    }

    set_cached("prediction", result, f"{symbol.upper()}_{forecast_days}")
    return result
