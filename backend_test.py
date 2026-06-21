#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class CryptoMLAPITester:
    def __init__(self, base_url="https://crypto-ml-forecast.preview.emergentagent.com"):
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

    def test_signup(self):
        """Test user signup functionality"""
        try:
            response = requests.post(
                f"{self.api_url}/auth/signup",
                json={"email": self.test_email, "password": self.test_password},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'token' in data and 'email' in data:
                    self.token = data['token']
                    self.log_test("User Signup", True)
                    return True
                else:
                    self.log_test("User Signup", False, "Missing token or email in response")
            else:
                self.log_test("User Signup", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("User Signup", False, f"Exception: {str(e)}")
        return False

    def test_login(self):
        """Test user login functionality"""
        try:
            response = requests.post(
                f"{self.api_url}/auth/login",
                json={"email": self.test_email, "password": self.test_password},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'token' in data and 'email' in data:
                    self.token = data['token']
                    self.log_test("User Login", True)
                    return True
                else:
                    self.log_test("User Login", False, "Missing token or email in response")
            else:
                self.log_test("User Login", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("User Login", False, f"Exception: {str(e)}")
        return False

    def test_protected_route(self):
        """Test protected route with JWT token"""
        if not self.token:
            self.log_test("Protected Route (/auth/me)", False, "No token available")
            return False
            
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'email' in data and data['email'] == self.test_email:
                    self.log_test("Protected Route (/auth/me)", True)
                    return True
                else:
                    self.log_test("Protected Route (/auth/me)", False, "Invalid user data returned")
            else:
                self.log_test("Protected Route (/auth/me)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Protected Route (/auth/me)", False, f"Exception: {str(e)}")
        return False

    def test_crypto_list(self):
        """Test cryptocurrency list endpoint"""
        try:
            response = requests.get(f"{self.api_url}/crypto/list", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 70:
                    # Check if each crypto has required fields
                    sample_crypto = data[0]
                    required_fields = ['id', 'symbol', 'name']
                    if all(field in sample_crypto for field in required_fields):
                        self.log_test("Crypto List (70+ cryptos)", True)
                        return True
                    else:
                        self.log_test("Crypto List (70+ cryptos)", False, "Missing required fields in crypto data")
                else:
                    self.log_test("Crypto List (70+ cryptos)", False, f"Expected 70+ cryptos, got {len(data) if isinstance(data, list) else 'invalid data'}")
            else:
                self.log_test("Crypto List (70+ cryptos)", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Crypto List (70+ cryptos)", False, f"Exception: {str(e)}")
        return False

    def test_crypto_prices(self):
        """Test cryptocurrency prices from CoinGecko API"""
        try:
            response = requests.get(f"{self.api_url}/crypto/prices", timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    # Check if price data has required fields
                    sample_price = data[0]
                    required_fields = ['id', 'symbol', 'name', 'current_price', 'price_change_percentage_24h']
                    if all(field in sample_price for field in required_fields):
                        self.log_test("Crypto Prices (CoinGecko API)", True)
                        return True
                    else:
                        self.log_test("Crypto Prices (CoinGecko API)", False, "Missing required fields in price data")
                else:
                    self.log_test("Crypto Prices (CoinGecko API)", False, "No price data returned")
            else:
                self.log_test("Crypto Prices (CoinGecko API)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Crypto Prices (CoinGecko API)", False, f"Exception: {str(e)}")
        return False

    def test_historical_data(self):
        """Test historical data endpoint"""
        try:
            # Test with Bitcoin
            response = requests.get(f"{self.api_url}/crypto/bitcoin/historical?days=7", timeout=20)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['prices', 'market_caps', 'total_volumes']
                if all(field in data for field in required_fields):
                    if isinstance(data['prices'], list) and len(data['prices']) > 0:
                        self.log_test("Historical Data (Bitcoin 7D)", True)
                        return True
                    else:
                        self.log_test("Historical Data (Bitcoin 7D)", False, "Empty or invalid prices data")
                else:
                    self.log_test("Historical Data (Bitcoin 7D)", False, "Missing required fields in historical data")
            else:
                self.log_test("Historical Data (Bitcoin 7D)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Historical Data (Bitcoin 7D)", False, f"Exception: {str(e)}")
        return False

    def test_ml_predictions(self):
        """Test ML prediction generation"""
        try:
            # Test with Bitcoin
            response = requests.get(f"{self.api_url}/predictions/bitcoin?days=30", timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['crypto_id', 'crypto_name', 'predictions', 'dates']
                if all(field in data for field in required_fields):
                    predictions = data['predictions']
                    expected_models = ['linear_regression', 'random_forest', 'moving_average', 'simple_trend']
                    if all(model in predictions for model in expected_models):
                        # Check if predictions have 7 days of data
                        if len(data['dates']) == 7 and len(predictions['linear_regression']) == 7:
                            self.log_test("ML Predictions (4 models, 7 days)", True)
                            return True
                        else:
                            self.log_test("ML Predictions (4 models, 7 days)", False, f"Expected 7 days, got {len(data['dates'])} dates")
                    else:
                        self.log_test("ML Predictions (4 models, 7 days)", False, "Missing expected ML models")
                else:
                    self.log_test("ML Predictions (4 models, 7 days)", False, "Missing required fields in prediction data")
            else:
                self.log_test("ML Predictions (4 models, 7 days)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("ML Predictions (4 models, 7 days)", False, f"Exception: {str(e)}")
        return False

    def test_invalid_login(self):
        """Test login with invalid credentials"""
        try:
            response = requests.post(
                f"{self.api_url}/auth/login",
                json={"email": "invalid@example.com", "password": "wrongpassword"},
                timeout=10
            )
            
            if response.status_code == 401:
                self.log_test("Invalid Login (401 Expected)", True)
                return True
            else:
                self.log_test("Invalid Login (401 Expected)", False, f"Expected 401, got {response.status_code}")
        except Exception as e:
            self.log_test("Invalid Login (401 Expected)", False, f"Exception: {str(e)}")
        return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Crypto ML Backend API Tests")
        print(f"📡 Testing API at: {self.api_url}")
        print("=" * 60)

        # Authentication tests
        print("\n🔐 Authentication Tests:")
        self.test_signup()
        self.test_login()
        self.test_protected_route()
        self.test_invalid_login()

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

def main():
    tester = CryptoMLAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())