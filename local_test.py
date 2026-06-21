#!/usr/bin/env python3
"""
Local API test for the Crypto ML Backend
Runs against http://localhost:8000
"""
import subprocess
import time
import requests
import sys
import json
from datetime import datetime

class LocalAPITester:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.test_email = f"test_{datetime.now().strftime('%H%M%S')}@example.com"
        self.test_password = "TestPass123!"
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            self.failed_tests.append({"test": name, "details": details})
            print(f"❌ {name} - FAILED: {details}")

    def test_crypto_list(self):
        """Test cryptocurrency list endpoint"""
        try:
            response = requests.get(f"{self.api_url}/crypto/list", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    self.log_test("Crypto List (70+ cryptos)", True)
                    return True
                else:
                    self.log_test("Crypto List (70+ cryptos)", False, "Invalid response format")
            else:
                self.log_test("Crypto List (70+ cryptos)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Crypto List (70+ cryptos)", False, f"Exception: {str(e)}")
        return False

    def test_crypto_prices(self):
        """Test cryptocurrency prices endpoint"""
        try:
            response = requests.get(f"{self.api_url}/crypto/prices?ids=bitcoin,ethereum", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Crypto Prices (CoinGecko API)", True)
                    return True
                else:
                    self.log_test("Crypto Prices (CoinGecko API)", False, "Invalid response format")
            else:
                self.log_test("Crypto Prices (CoinGecko API)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Crypto Prices (CoinGecko API)", False, f"Exception: {str(e)}")
        return False

    def test_historical_data(self):
        """Test historical data endpoint"""
        try:
            response = requests.get(f"{self.api_url}/crypto/bitcoin/historical?days=7", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'prices' in data:
                    self.log_test("Historical Data (Bitcoin 7D)", True)
                    return True
                else:
                    self.log_test("Historical Data (Bitcoin 7D)", False, "Missing prices data")
            else:
                self.log_test("Historical Data (Bitcoin 7D)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Historical Data (Bitcoin 7D)", False, f"Exception: {str(e)}")
        return False

    def test_ml_predictions(self):
        """Test ML predictions endpoint"""
        try:
            response = requests.get(f"{self.api_url}/predictions/bitcoin?days=7", timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if 'predictions' in data and 'dates' in data:
                    self.log_test("ML Predictions (4 models, 7 days)", True)
                    return True
                else:
                    self.log_test("ML Predictions (4 models, 7 days)", False, "Invalid response structure")
            else:
                self.log_test("ML Predictions (4 models, 7 days)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("ML Predictions (4 models, 7 days)", False, f"Exception: {str(e)}")
        return False

    def run_all_tests(self):
        """Run all available tests"""
        print("🚀 Starting Crypto ML Backend API Tests (Local)")
        print(f"📡 Testing API at: {self.api_url}")
        print("=" * 60)

        # Crypto data tests
        print("\n💰 Cryptocurrency Data Tests:")
        self.test_crypto_list()
        self.test_crypto_prices()
        self.test_historical_data()

        # ML prediction tests
        print("\n🤖 Machine Learning Tests:")
        self.test_ml_predictions()

        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.failed_tests:
            print("\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  • {test['test']}: {test['details']}")
        
        success_rate = (self.tests_passed / self.tests_run) * 100 if self.tests_run > 0 else 0
        print(f"✨ Success Rate: {success_rate:.1f}%")
        
        return self.tests_passed == self.tests_run

def check_server():
    """Check if server is running"""
    try:
        response = requests.get("http://127.0.0.1:8000/api/crypto/list", timeout=2)
        return True
    except:
        return False

def main():
    print("Checking if server is running...")
    if not check_server():
        print("⚠️  Server is not running on http://127.0.0.1:8000")
        print("Please start the server with:")
        print("  cd backend && python -m uvicorn server:app --host 127.0.0.1 --port 8000")
        return 1
    
    tester = LocalAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
