#!/usr/bin/env python3
"""
Backend API Testing for LocalVibe Business Discovery App
Tests all API endpoints for functionality and data integrity
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, List, Any

class LocalVibeAPITester:
    def __init__(self, base_url="https://local-discovery-10.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.admin_token = None
        self.user_token = None
        
    def log_test(self, name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            
        result = {
            "test_name": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        if response_data and isinstance(response_data, dict):
            result["response_sample"] = str(response_data)[:200] + "..." if len(str(response_data)) > 200 else str(response_data)
            
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")
        if not success and response_data:
            print(f"    Response: {response_data}")
        print()

    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                expected_message = "LocalVibe API"
                if expected_message in data.get("message", ""):
                    self.log_test("API Root Endpoint", True, f"Status: {response.status_code}, Message: {data.get('message')}")
                else:
                    self.log_test("API Root Endpoint", False, f"Unexpected message: {data.get('message')}")
            else:
                self.log_test("API Root Endpoint", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("API Root Endpoint", False, f"Connection error: {str(e)}")

    def test_seed_data(self):
        """Test data seeding endpoint"""
        try:
            response = requests.post(f"{self.api_url}/seed", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                # Check if data was created or already exists
                if "businesses_created" in data or "ya existen" in data.get("message", ""):
                    self.log_test("Seed Data Endpoint", True, f"Status: {response.status_code}, Response: {data}")
                else:
                    self.log_test("Seed Data Endpoint", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Seed Data Endpoint", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Seed Data Endpoint", False, f"Connection error: {str(e)}")

    def test_get_banners(self):
        """Test banners endpoint"""
        try:
            response = requests.get(f"{self.api_url}/banners", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    banner_count = len(data)
                    # Check banner structure if any exist
                    if banner_count > 0:
                        banner = data[0]
                        required_fields = ["id", "image", "title", "active"]
                        missing_fields = [field for field in required_fields if field not in banner]
                        
                        if not missing_fields:
                            self.log_test("Get Banners Endpoint", True, f"Found {banner_count} banners with correct structure")
                        else:
                            self.log_test("Get Banners Endpoint", False, f"Missing fields in banner: {missing_fields}")
                    else:
                        self.log_test("Get Banners Endpoint", True, "No banners found (empty array)")
                else:
                    self.log_test("Get Banners Endpoint", False, f"Expected array, got: {type(data)}")
            else:
                self.log_test("Get Banners Endpoint", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Get Banners Endpoint", False, f"Connection error: {str(e)}")

    def test_get_businesses(self):
        """Test businesses endpoint with various filters"""
        # Test 1: Get all businesses
        try:
            response = requests.get(f"{self.api_url}/businesses", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    business_count = len(data)
                    if business_count > 0:
                        business = data[0]
                        required_fields = ["id", "name", "type", "description", "logo", "address", "phone", "rating"]
                        missing_fields = [field for field in required_fields if field not in business]
                        
                        if not missing_fields:
                            self.log_test("Get All Businesses", True, f"Found {business_count} businesses with correct structure")
                        else:
                            self.log_test("Get All Businesses", False, f"Missing fields: {missing_fields}")
                    else:
                        self.log_test("Get All Businesses", False, "No businesses found")
                else:
                    self.log_test("Get All Businesses", False, f"Expected array, got: {type(data)}")
            else:
                self.log_test("Get All Businesses", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Get All Businesses", False, f"Connection error: {str(e)}")

        # Test 2: Filter by business type (restaurant - default)
        try:
            response = requests.get(f"{self.api_url}/businesses?type=restaurant", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    restaurant_count = len(data)
                    # Verify all returned businesses are restaurants
                    all_restaurants = all(business.get("type") == "restaurant" for business in data)
                    
                    if all_restaurants:
                        self.log_test("Filter Restaurants", True, f"Found {restaurant_count} restaurants, all correctly filtered")
                    else:
                        wrong_types = [b.get("type") for b in data if b.get("type") != "restaurant"]
                        self.log_test("Filter Restaurants", False, f"Found non-restaurant types: {set(wrong_types)}")
                else:
                    self.log_test("Filter Restaurants", False, f"Expected array, got: {type(data)}")
            else:
                self.log_test("Filter Restaurants", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Filter Restaurants", False, f"Connection error: {str(e)}")

        # Test 3: Test other business types
        business_types = ["cafe", "hotel", "transport"]
        for biz_type in business_types:
            try:
                response = requests.get(f"{self.api_url}/businesses?type={biz_type}", timeout=10)
                success = response.status_code == 200
                
                if success:
                    data = response.json()
                    if isinstance(data, list):
                        count = len(data)
                        all_correct_type = all(business.get("type") == biz_type for business in data)
                        
                        if all_correct_type:
                            self.log_test(f"Filter {biz_type.title()}", True, f"Found {count} {biz_type}s, all correctly filtered")
                        else:
                            wrong_types = [b.get("type") for b in data if b.get("type") != biz_type]
                            self.log_test(f"Filter {biz_type.title()}", False, f"Found wrong types: {set(wrong_types)}")
                    else:
                        self.log_test(f"Filter {biz_type.title()}", False, f"Expected array, got: {type(data)}")
                else:
                    self.log_test(f"Filter {biz_type.title()}", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test(f"Filter {biz_type.title()}", False, f"Connection error: {str(e)}")

        # Test 4: Geolocation filtering (CDMX coordinates)
        try:
            lat, lng = 19.4326, -99.1332  # CDMX center
            response = requests.get(f"{self.api_url}/businesses?lat={lat}&lng={lng}&radius=50", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    # Check if distance is calculated
                    has_distance = any("distance" in business for business in data)
                    if has_distance:
                        self.log_test("Geolocation Filtering", True, f"Found {len(data)} businesses with distance calculation")
                    else:
                        self.log_test("Geolocation Filtering", False, "Distance not calculated for businesses")
                else:
                    self.log_test("Geolocation Filtering", False, f"Expected array, got: {type(data)}")
            else:
                self.log_test("Geolocation Filtering", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Geolocation Filtering", False, f"Connection error: {str(e)}")

    def test_get_specific_business(self):
        """Test getting a specific business by ID"""
        # First get a business ID
        try:
            response = requests.get(f"{self.api_url}/businesses", timeout=10)
            if response.status_code == 200:
                businesses = response.json()
                if businesses and len(businesses) > 0:
                    business_id = businesses[0]["id"]
                    
                    # Test getting specific business
                    response = requests.get(f"{self.api_url}/businesses/{business_id}", timeout=10)
                    success = response.status_code == 200
                    
                    if success:
                        data = response.json()
                        if isinstance(data, dict) and data.get("id") == business_id:
                            self.log_test("Get Specific Business", True, f"Successfully retrieved business: {data.get('name')}")
                        else:
                            self.log_test("Get Specific Business", False, f"ID mismatch or wrong format: {data}")
                    else:
                        self.log_test("Get Specific Business", False, f"Status: {response.status_code}", response.text)
                else:
                    self.log_test("Get Specific Business", False, "No businesses available to test with")
            else:
                self.log_test("Get Specific Business", False, "Could not fetch businesses list for testing")
                
        except Exception as e:
            self.log_test("Get Specific Business", False, f"Connection error: {str(e)}")

        # Test 404 for non-existent business
        try:
            fake_id = "non-existent-business-id"
            response = requests.get(f"{self.api_url}/businesses/{fake_id}", timeout=10)
            success = response.status_code == 404
            
            if success:
                self.log_test("Get Non-existent Business (404)", True, "Correctly returned 404 for non-existent business")
            else:
                self.log_test("Get Non-existent Business (404)", False, f"Expected 404, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Get Non-existent Business (404)", False, f"Connection error: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting LocalVibe Backend API Tests")
        print("=" * 50)
        
        # Test API connectivity first
        self.test_api_root()
        
        # Seed data (this should be idempotent)
        self.test_seed_data()
        
        # Test all endpoints
        self.test_get_banners()
        self.test_get_businesses()
        self.test_get_specific_business()
        
        # Print summary
        print("=" * 50)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! Backend API is working correctly.")
            return True
        else:
            failed_tests = [test for test in self.test_results if not test["success"]]
            print(f"❌ {len(failed_tests)} tests failed:")
            for test in failed_tests:
                print(f"   - {test['test_name']}: {test['details']}")
            return False

    def get_test_summary(self):
        """Get detailed test summary for reporting"""
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "failed_tests": self.tests_run - self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "test_results": self.test_results
        }

def main():
    """Main test execution"""
    tester = LocalVibeAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    summary = tester.get_test_summary()
    with open("/app/backend_test_results.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())