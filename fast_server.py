#!/usr/bin/env python3
"""
Simple working server - no external ML dependencies
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta, timezone
import requests

app = FastAPI(title="Crypto ML Forecast - Live Data")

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

@app.get("/")
async def root():
    return {
        "status": "Server Running",
        "message": "Crypto ML Forecast API",
        "version": "1.0.0",
        "available_endpoints": {
            "/cryptos": "List all supported cryptocurrencies",
            "/prices": "Get current prices",
            "/prices?ids=bitcoin,ethereum": "Get specific crypto prices",
            "/health": "Server health check"
        }
    }

@app.get("/health")
async def health():
    return {
        "status": "OK",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/cryptos")
async def get_cryptos():
    return {
        "cryptos": CRYPTOS,
        "count": len(CRYPTOS)
    }

@app.get("/prices")
async def get_prices(ids: str = None):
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
                "price_change_24h": item.get('price_change_24h'),
                "market_cap": item.get('market_cap'),
                "last_updated": item['last_updated']
            })
        return {
            "prices": prices,
            "count": len(prices),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        return {
            "error": str(e),
            "message": "Failed to fetch prices from CoinGecko API"
        }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("[*] Starting Crypto ML Server")
    print("[*] Running on http://0.0.0.0:8001")
    print("[*] API Docs: http://localhost:8001/docs")
    print("="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8001)
