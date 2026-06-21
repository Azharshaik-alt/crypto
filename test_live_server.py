#!/usr/bin/env python3
import requests
import json
from datetime import datetime

print("\n" + "="*70)
print("[*] CRYPTO ML FORECAST SERVER - LIVE TEST")
print("="*70)

base_url = "http://localhost:8001"

# Test 1: Health Check
print("\n[Test 1] Health Check")
try:
    response = requests.get(f"{base_url}/health", timeout=5)
    if response.status_code == 200:
        print("[+] Server is healthy")
        print(f"    Status: {response.json()['status']}")
    else:
        print(f"[-] Server returned {response.status_code}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 2: Root Endpoint
print("\n[Test 2] Server Info")
try:
    response = requests.get(f"{base_url}/", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] {data['status']}")
        print(f"    Message: {data['message']}")
        print(f"    Version: {data['version']}")
    else:
        print(f"[-] Server returned {response.status_code}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 3: List Cryptocurrencies
print("\n[Test 3] List Cryptocurrencies")
try:
    response = requests.get(f"{base_url}/cryptos", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] Found {data['count']} cryptocurrencies")
        for crypto in data['cryptos']:
            print(f"    * {crypto['symbol']}: {crypto['name']}")
    else:
        print(f"[-] Server returned {response.status_code}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 4: Get Current Prices
print("\n[Test 4] Get Current Prices (Bitcoin & Ethereum)")
try:
    response = requests.get(f"{base_url}/prices?ids=bitcoin,ethereum", timeout=10)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] Got {data['count']} prices")
        for price in data['prices']:
            print(f"    {price['symbol']}: ${price['current_price']:,.2f}")
        print(f"    Updated: {data['updated_at']}")
    else:
        print(f"[-] Server returned {response.status_code}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 5: Get All Prices
print("\n[Test 5] Get All Cryptocurrency Prices")
try:
    response = requests.get(f"{base_url}/prices", timeout=15)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] Got prices for {data['count']} cryptocurrencies")
        for price in data['prices'][:3]:
            print(f"    {price['symbol']}: ${price['current_price']:,.2f} (24h: {price['price_change_24h']:.2f}%)")
    else:
        print(f"[-] Server returned {response.status_code}")
except Exception as e:
    print(f"[-] Error: {e}")

print("\n" + "="*70)
print("[+] All tests completed!")
print("[*] API Documentation: http://localhost:8000/docs")
print("="*70 + "\n")
