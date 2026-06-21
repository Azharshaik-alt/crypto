#!/usr/bin/env python3
"""
Simple mock server for testing crypto predictions
No MongoDB required
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime, timedelta, timezone
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import requests

app = FastAPI(title="Crypto ML Forecast - Demo")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

CRYPTOS = [
    {"id": "bitcoin", "symbol": "BTC", "name": "Bitcoin"},
    {"id": "ethereum", "symbol": "ETH", "name": "Ethereum"},
    {"id": "cardano", "symbol": "ADA", "name": "Cardano"},
    {"id": "ripple", "symbol": "XRP", "name": "Ripple"},
    {"id": "litecoin", "symbol": "LTC", "name": "Litecoin"},
]

class PredictionResult(BaseModel):
    crypto_id: str
    crypto_name: str
    current_price: float
    predictions: Dict[str, List[float]]
    dates: List[str]
    created_at: str

@app.get("/")
async def root():
    return {
        "message": "Crypto ML Forecast API - Demo",
        "version": "1.0.0",
        "endpoints": {
            "cryptos": "/cryptos",
            "prices": "/prices",
            "predictions": "/predictions/{crypto_id}"
        }
    }

@app.get("/cryptos")
async def get_cryptos():
    return CRYPTOS

@app.get("/prices")
async def get_prices(ids: Optional[str] = None):
    """Get current prices from CoinGecko API"""
    try:
        if not ids:
            ids = ','.join([c['id'] for c in CRYPTOS])
        
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {
            'vs_currency': 'usd',
            'ids': ids,
            'order': 'market_cap_desc',
            'per_page': 100,
            'page': 1,
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        prices = []
        for item in data:
            prices.append({
                "id": item['id'],
                "symbol": item['symbol'].upper(),
                "name": item['name'],
                "current_price": item['current_price'],
                "market_cap": item.get('market_cap'),
                "last_updated": item['last_updated']
            })
        return prices
    except Exception as e:
        return {"error": str(e), "message": "Failed to fetch prices"}

@app.get("/predictions/{crypto_id}")
async def get_predictions(crypto_id: str, days: int = 7):
    """Generate price predictions using ML models"""
    try:
        # Fetch historical data
        url = f"https://api.coingecko.com/api/v3/coins/{crypto_id}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': 365,
        }
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        prices = np.array([p[1] for p in data['prices']])
        
        if len(prices) < 10:
            return {"error": "Insufficient data"}
        
        # Prepare data for ML models
        X = np.array(range(len(prices))).reshape(-1, 1)
        y = prices
        
        # Linear Regression
        lr = LinearRegression()
        lr.fit(X, y)
        future_X = np.array(range(len(prices), len(prices) + days)).reshape(-1, 1)
        lr_pred = lr.predict(future_X).tolist()
        
        # Random Forest
        rf = RandomForestRegressor(n_estimators=50, random_state=42)
        rf.fit(X, y)
        rf_pred = rf.predict(future_X).tolist()
        
        # Moving Average
        ma_pred = [np.mean(prices[-10:])] * days
        
        # Simple Trend
        trend = (prices[-1] - prices[-30]) / 30
        simple_pred = [prices[-1] + trend * (i + 1) for i in range(days)]
        
        # Generate future dates
        future_dates = [
            (datetime.now(timezone.utc) + timedelta(days=i)).strftime('%Y-%m-%d')
            for i in range(1, days + 1)
        ]
        
        # Get crypto name
        crypto_name = next((c['name'] for c in CRYPTOS if c['id'] == crypto_id), crypto_id)
        
        return PredictionResult(
            crypto_id=crypto_id,
            crypto_name=crypto_name,
            current_price=float(prices[-1]),
            predictions={
                "linear_regression": lr_pred,
                "random_forest": rf_pred,
                "moving_average": ma_pred,
                "simple_trend": simple_pred
            },
            dates=future_dates,
            created_at=datetime.now(timezone.utc).isoformat()
        )
        
    except Exception as e:
        return {"error": str(e), "message": f"Failed to generate predictions for {crypto_id}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
