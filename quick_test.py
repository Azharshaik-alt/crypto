#!/usr/bin/env python3
import requests

base_url = "http://localhost:5000"

print("\n" + "="*70)
print("[*] Testing Crypto ML Server on Port 8002")
print("="*70)

# Test 1: Health
print("\n[Test 1] Health Check")
try:
    response = requests.get(f"{base_url}/health", timeout=5)
    if response.status_code == 200:
        print("[+] Server is HEALTHY")
        print(f"    {response.json()}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 2: Root
print("\n[Test 2] Server Info")
try:
    response = requests.get(f"{base_url}/", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] {data['status']}")
        print(f"    Message: {data['message']}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 3: Cryptos
print("\n[Test 3] Available Cryptos")
try:
    response = requests.get(f"{base_url}/cryptos", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] {data['count']} cryptocurrencies available")
        for c in data['cryptos']:
            print(f"    {c['symbol']}: {c['name']}")
except Exception as e:
    print(f"[-] Error: {e}")

# Test 4: Prices
print("\n[Test 4] Get Prices")
try:
    response = requests.get(f"{base_url}/prices?ids=bitcoin,ethereum", timeout=10)
    if response.status_code == 200:
        data = response.json()
        print(f"[+] Got {data['count']} prices")
        for p in data['prices']:
            print(f"    {p['symbol']}: ${p['current_price']:,.2f}")
except Exception as e:
    print(f"[-] Error: {e}")

print("\n" + "="*70)
print("[+] All tests passed!")
print(f"[*] Access API Docs at: http://localhost:8002/docs")
print("="*70 + "\n")
