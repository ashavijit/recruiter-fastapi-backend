import requests
import json

API_BASE_URL = "http://localhost:8000/api/v1"

def test_recruiter_api():
    headers = {
        "Content-Type": "application/json"
    }
    
    test_recruiter_1 = {
        "name": "John Smith",
        "email": "john.smith@techcorp.com",
        "position": "Senior Recruiter",
        "company": "Tech Corp",
        "notes": "Interested in Python developers",
        "follow_up_interval": 7,
        "max_follow_ups": 3
    }
    
    test_recruiter_2 = {
        "name": "Jane Doe",
        "email": "jane.doe@startupinc.com",
        "position": "HR Manager",
        "company": "Startup Inc",
        "notes": "Looking for full-stack developers",
        "follow_up_interval": 5,
        "max_follow_ups": 2
    }
    
    print("Testing Recruiter API...")
    
    print("\nTest 1: Add first recruiter (should succeed)")
    response = requests.post(f"{API_BASE_URL}/recruiter/add-recruiter", 
                           json=test_recruiter_1, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    print("\nTest 2: Add duplicate recruiter (same email)...")
    response = requests.post(f"{API_BASE_URL}/recruiter/add-recruiter", 
                           json=test_recruiter_1, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    print("\nTest 3: Add recruiter with different email (should succeed)")
    response = requests.post(f"{API_BASE_URL}/recruiter/add-recruiter", 
                           json=test_recruiter_2, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    print("\nTest 4: Get all recruiters")
    response = requests.get(f"{API_BASE_URL}/recruiter/get-recruiters", headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_recruiter_api() 