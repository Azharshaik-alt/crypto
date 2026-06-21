from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import requests
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

# In-memory storage (for demo purposes)
users_db = {}

app = FastAPI(title="Crypto ML Forecast Demo")
api_router = APIRouter(prefix="/api")

security = HTTPBearer()

JWT_SECRET = 'crypto-ml-secret-key-demo'
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

CRYPTO_LIST = [
    {"id": "bitcoin", "symbol": "BTC", "name": "Bitcoin"},
    {"id": "ethereum", "symbol": "ETH", "name": "Ethereum"},
    {"id": "cardano", "symbol": "ADA", "name": "Cardano"},
    {"id": "ripple", "symbol": "XRP", "name": "Ripple"},
    {"id": "litecoin", "symbol": "LTC", "name": "Litecoin"},
]

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserSignup(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    token: str
    email: str

class CryptoPrice(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    symbol: str
    name: str
    current_price: float
    price_change_24h: Optional[float] = 0.0
    price_change_percentage_24h: Optional[float] = 0.0
    market_cap: Optional[float] = 0.0
    total_volume: Optional[float] = 0.0
    high_24h: Optional[float] = 0.0
    low_24h: Optional[float] = 0.0
    last_updated: str

class HistoricalData(BaseModel):
    prices: List[List[float]]
    market_caps: List[List[float]]
    total_volumes: List[List[float]]

class PredictionResult(BaseModel):
    model_config = ConfigDict(extra="ignore")
    crypto_id: str
    crypto_name: str
    predictions: Dict[str, List[float]]
    dates: List[str]
    created_at: str

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(email: str) -> str:
    payload = {
        'email': email,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email = payload.get('email')
        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

@api_router.post("/auth/signup", response_model=TokenResponse)
async def signup(user_data: UserSignup):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    users_db[user_data.email] = {
        'id': user.id,
        'email': user.email,
        'password_hash': user.password_hash,
        'created_at': user.created_at.isoformat()
    }
    
    token = create_token(user.email)
    return TokenResponse(token=token, email=user.email)

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = users_db.get(credentials.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token(user['email'])
    return TokenResponse(token=token, email=user['email'])

@api_router.get("/auth/me")
async def get_current_user(email: str = Depends(verify_token)):
    user = users_db.get(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        'id': user['id'],
        'email': user['email'],
        'created_at': user['created_at']
    }

@api_router.get("/crypto/list")
async def get_crypto_list():
    return CRYPTO_LIST

@api_router.get("/crypto/prices")
async def get_crypto_prices(ids: Optional[str] = None):
    if not ids:
        ids = ','.join([c['id'] for c in CRYPTO_LIST])
    
    try:
        url = f"https://api.coingecko.com/api/v3/coins/markets"
        params = {
            'vs_currency': 'usd',
            'ids': ids,
            'order': 'market_cap_desc',
            'per_page': 100,
            'page': 1,
            'sparkline': False
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        prices = []
        for item in data:
            prices.append(CryptoPrice(
                id=item['id'],
                symbol=item['symbol'].upper(),
                name=item['name'],
                current_price=item['current_price'],
                price_change_24h=item.get('price_change_24h', 0),
                price_change_percentage_24h=item.get('price_change_percentage_24h', 0),
                market_cap=item.get('market_cap', 0),
                total_volume=item.get('total_volume', 0),
                high_24h=item.get('high_24h', 0),
                low_24h=item.get('low_24h', 0),
                last_updated=item['last_updated']
            ))
        
        return prices
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch prices: {str(e)}")

@api_router.get("/crypto/{crypto_id}/historical")
async def get_historical_data(crypto_id: str, days: int = 365):
    try:
        url = f"https://api.coingecko.com/api/v3/coins/{crypto_id}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': days
        }
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        return HistoricalData(
            prices=data['prices'],
            market_caps=data['market_caps'],
            total_volumes=data['total_volumes']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch historical data: {str(e)}")

@api_router.get("/predictions/{crypto_id}")
async def get_predictions(crypto_id: str, days: int = 30):
    try:
        historical_response = requests.get(
            f"https://api.coingecko.com/api/v3/coins/{crypto_id}/market_chart",
            params={'vs_currency': 'usd', 'days': days},
            timeout=15
        )
        historical_response.raise_for_status()
        historical_data = historical_response.json()
        
        prices = [p[1] for p in historical_data['prices']]
        
        if len(prices) < 10:
            raise HTTPException(status_code=400, detail="Insufficient historical data")
        
        prediction_days = 7
        
        X = np.array(range(len(prices))).reshape(-1, 1)
        y = np.array(prices)
        
        lr_model = LinearRegression()
        lr_model.fit(X, y)
        
        rf_model = RandomForestRegressor(n_estimators=50, random_state=42)
        rf_model.fit(X, y)
        
        future_X = np.array(range(len(prices), len(prices) + prediction_days)).reshape(-1, 1)
        
        lr_predictions = lr_model.predict(future_X).tolist()
        rf_predictions = rf_model.predict(future_X).tolist()
        
        moving_avg = np.mean(prices[-10:])
        ma_predictions = [moving_avg] * prediction_days
        
        last_price = prices[-1]
        trend = (prices[-1] - prices[-10]) / 10
        simple_predictions = [last_price + trend * (i + 1) for i in range(prediction_days)]
        
        future_dates = []
        for i in range(1, prediction_days + 1):
            future_date = datetime.now(timezone.utc) + timedelta(days=i)
            future_dates.append(future_date.strftime('%Y-%m-%d'))
        
        crypto_info = next((c for c in CRYPTO_LIST if c['id'] == crypto_id), None)
        crypto_name = crypto_info['name'] if crypto_info else crypto_id
        
        result = PredictionResult(
            crypto_id=crypto_id,
            crypto_name=crypto_name,
            predictions={
                'linear_regression': lr_predictions,
                'random_forest': rf_predictions,
                'moving_average': ma_predictions,
                'simple_trend': simple_predictions
            },
            dates=future_dates,
            created_at=datetime.now(timezone.utc).isoformat()
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate predictions: {str(e)}")

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Crypto ML Forecast API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
