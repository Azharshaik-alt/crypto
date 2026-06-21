#!/usr/bin/env python3
import requests
import time

# Test the server
base_url = "http://localhost:8000"

print("Testing server connectivity...")
print("=" * 60)

try:
    response = requests.get(f"{base_url}/", timeout=5)
    print(f"✅ Server is reachable!")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"❌ Cannot reach server at {base_url}")
    print(f"Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check if the server is running")
    print("2. Try running: python -m uvicorn demo_server:app --host 0.0.0.0 --port 8000")
    print("3. Or on a different port: python -m uvicorn demo_server:app --host 0.0.0.0 --port 8001")

print("\n" + "=" * 60)
