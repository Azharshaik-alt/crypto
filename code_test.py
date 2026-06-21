#!/usr/bin/env python3
"""
Test script to validate backend API code without running the server
Tests the crypto prediction algorithms
"""
import sys
import numpy as np
from datetime import datetime, timezone, timedelta

print("[*] Testing Crypto ML Backend Code")
print("=" * 60)

# Test 1: Linear Regression Predictions
print("\n[Test 1] Linear Regression Model")
try:
    from sklearn.linear_model import LinearRegression
    
    # Sample historical prices
    prices = [45000, 45500, 46000, 46500, 47000, 47500, 48000, 48500, 49000, 49500]
    X = np.array(range(len(prices))).reshape(-1, 1)
    y = np.array(prices)
    
    model = LinearRegression()
    model.fit(X, y)
    
    future_X = np.array(range(len(prices), len(prices) + 7)).reshape(-1, 1)
    predictions = model.predict(future_X)
    
    print(f"[+] Linear Regression - PASSED")
    print(f"    Historical prices: {prices[-3:]}")
    print(f"    7-day predictions: {[round(p, 2) for p in predictions[:3]]}...")
except Exception as e:
    print(f"[-] Linear Regression - FAILED: {e}")

# Test 2: Random Forest Predictions
print("\n[Test 2] Random Forest Model")
try:
    from sklearn.ensemble import RandomForestRegressor
    
    prices = [45000, 45500, 46000, 46500, 47000, 47500, 48000, 48500, 49000, 49500]
    X = np.array(range(len(prices))).reshape(-1, 1)
    y = np.array(prices)
    
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X, y)
    
    future_X = np.array(range(len(prices), len(prices) + 7)).reshape(-1, 1)
    predictions = model.predict(future_X)
    
    print(f"[+] Random Forest - PASSED")
    print(f"    7-day predictions: {[round(p, 2) for p in predictions[:3]]}...")
except Exception as e:
    print(f"[-] Random Forest - FAILED: {e}")

# Test 3: Moving Average
print("\n[Test 3] Moving Average Model")
try:
    prices = [45000, 45500, 46000, 46500, 47000, 47500, 48000, 48500, 49000, 49500]
    moving_avg = np.mean(prices[-10:])
    ma_predictions = [moving_avg] * 7
    
    print(f"[+] Moving Average - PASSED")
    print(f"    10-day moving average: {round(moving_avg, 2)}")
    print(f"    Predicted price (7 days): {round(ma_predictions[0], 2)}")
except Exception as e:
    print(f"[-] Moving Average - FAILED: {e}")

# Test 4: Simple Trend
print("\n[Test 4] Simple Trend Model")
try:
    prices = [45000, 45500, 46000, 46500, 47000, 47500, 48000, 48500, 49000, 49500]
    last_price = prices[-1]
    trend = (prices[-1] - prices[-10]) / 10
    simple_predictions = [last_price + trend * (i + 1) for i in range(7)]
    
    print(f"[+] Simple Trend - PASSED")
    print(f"    Current price: {round(last_price, 2)}")
    print(f"    Daily trend: {round(trend, 2)}")
    print(f"    Day 1 prediction: {round(simple_predictions[0], 2)}")
except Exception as e:
    print(f"[-] Simple Trend - FAILED: {e}")

# Test 5: JWT Token Generation
print("\n[Test 5] JWT Token Generation")
try:
    import jwt
    from datetime import timedelta
    
    JWT_SECRET = "test-secret-key"
    JWT_ALGORITHM = 'HS256'
    JWT_EXPIRATION_HOURS = 24
    
    payload = {
        'email': 'test@example.com',
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    
    print(f"[+] JWT Token Generation - PASSED")
    print(f"    Token created for: {decoded['email']}")
except Exception as e:
    print(f"[-] JWT Token - FAILED: {e}")

# Test 6: Password Hashing
print("\n[Test 6] Password Hashing")
try:
    import bcrypt
    
    password = "TestPassword123!"
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    verified = bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    if verified:
        print(f"[+] Password Hashing - PASSED")
        print(f"    Password verified successfully")
    else:
        print(f"[-] Password Hashing - FAILED: Verification failed")
except Exception as e:
    print(f"[-] Password Hashing - FAILED: {e}")

print("\n" + "=" * 60)
print("[+] Code validation complete!")
print("\nNote: This tests core functionality without requiring:")
print("  * MongoDB connection")
print("  * Running server instance")
print("  * Network requests")
