import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_recruiter_api():
    """Test the recruiter API endpoints."""
    
    # Test data
    test_recruiter = {
        "name": "John Doe",
        "email": "avijisen.me@gmail.com",
        "position": "Senior Developer",
        "company": "Tech Corp",
        "notes": "Great candidate for backend position",
        "follow_up_interval": 7,
        "max_follow_ups": 3
    }
    
    print("Testing Recruiter API...")
    print("=" * 50)
    
    # Test 1: Add first recruiter (should succeed)
    print("1. Adding first recruiter...")
    response = requests.post(f"{BASE_URL}/recruiter/add-recruiter", json=test_recruiter)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    
    # Test 2: Add duplicate recruiter (same email)...")
    print("2. Adding duplicate recruiter (same email)...")
    response = requests.post(f"{BASE_URL}/recruiter/add-recruiter", json=test_recruiter)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    
    # Test 3: Add recruiter with different email (should succeed)
    print("3. Adding recruiter with different email...")
    test_recruiter2 = test_recruiter.copy()
    test_recruiter2["email"] = "avijisen.me@gmail.com"
    test_recruiter2["name"] = "Jane Smith"
    response = requests.post(f"{BASE_URL}/recruiter/add-recruiter", json=test_recruiter2)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    
    # Test 4: Get all recruiters
    print("4. Getting all recruiters...")
    response = requests.get(f"{BASE_URL}/recruiter/get-recruiters")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    print()
    
    print("Test completed!")

if __name__ == "__main__":
    test_recruiter_api() 