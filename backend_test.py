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

    def test_user_registration(self):
        """Test user registration endpoint"""
        try:
            # Test valid registration with unique phone
            timestamp = datetime.now().strftime('%H%M%S%f')
            test_user_data = {
                "full_name": "Test User",
                "email": f"testuser_{timestamp}@test.com",
                "phone": f"+5255123456{timestamp[-2:]}",  # Unique phone number
                "password": "testpass123",
                "confirm_password": "testpass123"
            }
            
            response = requests.post(f"{self.api_url}/auth/register", json=test_user_data, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if "access_token" in data and "user" in data:
                    self.user_token = data["access_token"]
                    user_data = data["user"]
                    if user_data.get("email") == test_user_data["email"] and not user_data.get("is_admin"):
                        self.log_test("User Registration", True, f"Successfully registered user: {user_data.get('full_name')}")
                    else:
                        self.log_test("User Registration", False, f"User data mismatch: {user_data}")
                else:
                    self.log_test("User Registration", False, f"Missing token or user data: {data}")
            else:
                self.log_test("User Registration", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("User Registration", False, f"Connection error: {str(e)}")

        # Test duplicate email registration
        try:
            response = requests.post(f"{self.api_url}/auth/register", json=test_user_data, timeout=10)
            success = response.status_code == 400
            
            if success:
                self.log_test("Duplicate Email Registration", True, "Correctly rejected duplicate email")
            else:
                self.log_test("Duplicate Email Registration", False, f"Expected 400, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Duplicate Email Registration", False, f"Connection error: {str(e)}")

        # Test invalid registration (password mismatch)
        try:
            invalid_data = test_user_data.copy()
            invalid_data["email"] = f"invalid_{timestamp}@test.com"
            invalid_data["phone"] = f"+5255987654{timestamp[-2:]}"
            invalid_data["confirm_password"] = "different_password"
            
            response = requests.post(f"{self.api_url}/auth/register", json=invalid_data, timeout=10)
            success = response.status_code == 422  # Validation error
            
            if success:
                self.log_test("Invalid Registration (Password Mismatch)", True, "Correctly rejected mismatched passwords")
            else:
                self.log_test("Invalid Registration (Password Mismatch)", False, f"Expected 422, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Invalid Registration (Password Mismatch)", False, f"Connection error: {str(e)}")

    def test_admin_login(self):
        """Test admin login endpoint"""
        try:
            admin_credentials = {
                "email": "admin@localvibe.mx",
                "password": "admin123"
            }
            
            response = requests.post(f"{self.api_url}/auth/login", json=admin_credentials, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if "access_token" in data and "user" in data:
                    self.admin_token = data["access_token"]
                    user_data = data["user"]
                    if user_data.get("is_admin") and user_data.get("email") == admin_credentials["email"]:
                        self.log_test("Admin Login", True, f"Successfully logged in admin: {user_data.get('full_name')}")
                    else:
                        self.log_test("Admin Login", False, f"User is not admin or email mismatch: {user_data}")
                else:
                    self.log_test("Admin Login", False, f"Missing token or user data: {data}")
            else:
                self.log_test("Admin Login", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin Login", False, f"Connection error: {str(e)}")

        # Test invalid login
        try:
            invalid_credentials = {
                "email": "admin@localvibe.mx",
                "password": "wrongpassword"
            }
            
            response = requests.post(f"{self.api_url}/auth/login", json=invalid_credentials, timeout=10)
            success = response.status_code == 401
            
            if success:
                self.log_test("Invalid Login", True, "Correctly rejected invalid credentials")
            else:
                self.log_test("Invalid Login", False, f"Expected 401, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Invalid Login", False, f"Connection error: {str(e)}")

    def test_auth_me_endpoint(self):
        """Test /auth/me endpoint with valid token"""
        if not self.admin_token:
            self.log_test("Auth Me Endpoint", False, "No admin token available for testing")
            return
            
        try:
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            response = requests.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if data.get("is_admin") and data.get("email") == "admin@localvibe.mx":
                    self.log_test("Auth Me Endpoint", True, f"Successfully retrieved admin profile: {data.get('full_name')}")
                else:
                    self.log_test("Auth Me Endpoint", False, f"Profile data mismatch: {data}")
            else:
                self.log_test("Auth Me Endpoint", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Auth Me Endpoint", False, f"Connection error: {str(e)}")

        # Test with invalid token
        try:
            headers = {"Authorization": "Bearer invalid_token"}
            response = requests.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
            success = response.status_code == 401
            
            if success:
                self.log_test("Auth Me Invalid Token", True, "Correctly rejected invalid token")
            else:
                self.log_test("Auth Me Invalid Token", False, f"Expected 401, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Auth Me Invalid Token", False, f"Connection error: {str(e)}")

    def test_admin_stats(self):
        """Test admin stats endpoint"""
        if not self.admin_token:
            self.log_test("Admin Stats", False, "No admin token available for testing")
            return
            
        try:
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            response = requests.get(f"{self.api_url}/admin/stats", headers=headers, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                required_fields = ["total_businesses", "total_banners", "active_banners", "total_users", "business_by_type"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_test("Admin Stats", True, f"Stats: {data['total_businesses']} businesses, {data['total_users']} users, {data['active_banners']} active banners")
                else:
                    self.log_test("Admin Stats", False, f"Missing fields: {missing_fields}")
            else:
                self.log_test("Admin Stats", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin Stats", False, f"Connection error: {str(e)}")

    def test_admin_users_endpoint(self):
        """Test admin users endpoint"""
        if not self.admin_token:
            self.log_test("Admin Users", False, "No admin token available for testing")
            return
            
        try:
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            response = requests.get(f"{self.api_url}/admin/users", headers=headers, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if isinstance(data, list):
                    user_count = len(data)
                    # Check if admin user is in the list
                    admin_found = any(user.get("email") == "admin@localvibe.mx" for user in data)
                    
                    if admin_found:
                        self.log_test("Admin Users", True, f"Found {user_count} users including admin")
                    else:
                        self.log_test("Admin Users", False, "Admin user not found in users list")
                else:
                    self.log_test("Admin Users", False, f"Expected array, got: {type(data)}")
            else:
                self.log_test("Admin Users", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Admin Users", False, f"Connection error: {str(e)}")

    def test_admin_banners_crud(self):
        """Test admin banner CRUD operations"""
        if not self.admin_token:
            self.log_test("Admin Banner CRUD", False, "No admin token available for testing")
            return
            
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        created_banner_id = None
        
        # Test create banner
        try:
            banner_data = {
                "image": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1200&h=400&fit=crop",
                "title": "Test Banner",
                "link": "https://test.com",
                "active": True,
                "order": 99
            }
            
            response = requests.post(f"{self.api_url}/admin/banners", json=banner_data, headers=headers, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if "id" in data and data.get("title") == banner_data["title"]:
                    created_banner_id = data["id"]
                    self.log_test("Create Banner", True, f"Successfully created banner: {data.get('title')}")
                else:
                    self.log_test("Create Banner", False, f"Banner data mismatch: {data}")
            else:
                self.log_test("Create Banner", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Create Banner", False, f"Connection error: {str(e)}")

        # Test update banner
        if created_banner_id:
            try:
                update_data = {
                    "title": "Updated Test Banner",
                    "active": False
                }
                
                response = requests.put(f"{self.api_url}/admin/banners/{created_banner_id}", json=update_data, headers=headers, timeout=10)
                success = response.status_code == 200
                
                if success:
                    data = response.json()
                    if data.get("title") == update_data["title"] and data.get("active") == update_data["active"]:
                        self.log_test("Update Banner", True, f"Successfully updated banner: {data.get('title')}")
                    else:
                        self.log_test("Update Banner", False, f"Update data mismatch: {data}")
                else:
                    self.log_test("Update Banner", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test("Update Banner", False, f"Connection error: {str(e)}")

        # Test delete banner
        if created_banner_id:
            try:
                response = requests.delete(f"{self.api_url}/admin/banners/{created_banner_id}", headers=headers, timeout=10)
                success = response.status_code == 200
                
                if success:
                    self.log_test("Delete Banner", True, "Successfully deleted test banner")
                else:
                    self.log_test("Delete Banner", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test("Delete Banner", False, f"Connection error: {str(e)}")

    def test_admin_business_crud(self):
        """Test admin business CRUD operations"""
        if not self.admin_token:
            self.log_test("Admin Business CRUD", False, "No admin token available for testing")
            return
            
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        created_business_id = None
        
        # Test create business
        try:
            business_data = {
                "name": "Test Restaurant",
                "type": "restaurant",
                "description": "A test restaurant for API testing purposes",
                "logo": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=100&h=100&fit=crop",
                "address": "Test Address 123, CDMX",
                "phone": "+52 55 9999 9999",
                "hours": "09:00 - 22:00",
                "latitude": 19.4326,
                "longitude": -99.1332,
                "rating": 4.5,
                "images": ["https://images.unsplash.com/photo-1767500263347-4eef1b448fc2?w=800"],
                "website": "https://testrestaurant.com"
            }
            
            response = requests.post(f"{self.api_url}/admin/businesses", json=business_data, headers=headers, timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                if "id" in data and data.get("name") == business_data["name"]:
                    created_business_id = data["id"]
                    self.log_test("Create Business", True, f"Successfully created business: {data.get('name')}")
                else:
                    self.log_test("Create Business", False, f"Business data mismatch: {data}")
            else:
                self.log_test("Create Business", False, f"Status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_test("Create Business", False, f"Connection error: {str(e)}")

        # Test update business
        if created_business_id:
            try:
                update_data = {
                    "name": "Updated Test Restaurant",
                    "rating": 4.8
                }
                
                response = requests.put(f"{self.api_url}/admin/businesses/{created_business_id}", json=update_data, headers=headers, timeout=10)
                success = response.status_code == 200
                
                if success:
                    data = response.json()
                    if data.get("name") == update_data["name"] and data.get("rating") == update_data["rating"]:
                        self.log_test("Update Business", True, f"Successfully updated business: {data.get('name')}")
                    else:
                        self.log_test("Update Business", False, f"Update data mismatch: {data}")
                else:
                    self.log_test("Update Business", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test("Update Business", False, f"Connection error: {str(e)}")

        # Test delete business
        if created_business_id:
            try:
                response = requests.delete(f"{self.api_url}/admin/businesses/{created_business_id}", headers=headers, timeout=10)
                success = response.status_code == 200
                
                if success:
                    self.log_test("Delete Business", True, "Successfully deleted test business")
                else:
                    self.log_test("Delete Business", False, f"Status: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_test("Delete Business", False, f"Connection error: {str(e)}")

    def test_non_admin_access_control(self):
        """Test that non-admin users cannot access admin endpoints"""
        if not self.user_token:
            self.log_test("Non-Admin Access Control", False, "No user token available for testing")
            return
            
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        # Test admin stats access
        try:
            response = requests.get(f"{self.api_url}/admin/stats", headers=headers, timeout=10)
            success = response.status_code == 403
            
            if success:
                self.log_test("Non-Admin Stats Access", True, "Correctly denied non-admin access to stats")
            else:
                self.log_test("Non-Admin Stats Access", False, f"Expected 403, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Non-Admin Stats Access", False, f"Connection error: {str(e)}")

        # Test admin users access
        try:
            response = requests.get(f"{self.api_url}/admin/users", headers=headers, timeout=10)
            success = response.status_code == 403
            
            if success:
                self.log_test("Non-Admin Users Access", True, "Correctly denied non-admin access to users")
            else:
                self.log_test("Non-Admin Users Access", False, f"Expected 403, got: {response.status_code}")
                
        except Exception as e:
            self.log_test("Non-Admin Users Access", False, f"Connection error: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting LocalVibe Backend API Tests (Auth & Admin)")
        print("=" * 60)
        
        # Test API connectivity first
        self.test_api_root()
        
        # Seed data (this should be idempotent)
        self.test_seed_data()
        
        # Test authentication system
        print("\n🔐 Testing Authentication System")
        print("-" * 40)
        self.test_user_registration()
        self.test_admin_login()
        self.test_auth_me_endpoint()
        
        # Test admin functionality
        print("\n👑 Testing Admin Functionality")
        print("-" * 40)
        self.test_admin_stats()
        self.test_admin_users_endpoint()
        self.test_admin_banners_crud()
        self.test_admin_business_crud()
        
        # Test access control
        print("\n🛡️ Testing Access Control")
        print("-" * 40)
        self.test_non_admin_access_control()
        
        # Test public endpoints (from previous tests)
        print("\n🌐 Testing Public Endpoints")
        print("-" * 40)
        self.test_get_banners()
        self.test_get_businesses()
        self.test_get_specific_business()
        
        # Print summary
        print("=" * 60)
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