#!/usr/bin/env python3
"""
Simple test script to verify the Recruiter Email System API endpoints.
Run this after starting the application to test basic functionality.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_signup():
    """Test user signup."""
    print("🔍 Testing user signup...")
    signup_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/signup", json=signup_data)
        if response.status_code == 200:
            print("✅ Signup successful")
            return response.json().get("data", {}).get("access_token")
        else:
            print(f"❌ Signup failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Signup error: {e}")
        return None

def test_login():
    """Test user login."""
    print("🔍 Testing user login...")
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            print("✅ Login successful")
            return response.json().get("data", {}).get("access_token")
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_add_recruiter(token):
    """Test adding a recruiter."""
    print("🔍 Testing add recruiter...")
    recruiter_data = {
        "name": "John Doe",
        "email": "john@techcorp.com",
        "position": "HR Manager",
        "company": "Tech Corp",
        "notes": "Contacted via LinkedIn",
        "follow_up_interval": 7,
        "max_follow_ups": 3
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(f"{BASE_URL}/recruiter/add-recruiter", 
                               json=recruiter_data, headers=headers)
        if response.status_code == 200:
            print("✅ Add recruiter successful")
            return response.json().get("data", {}).get("id")
        else:
            print(f"❌ Add recruiter failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Add recruiter error: {e}")
        return None

def test_get_recruiters(token):
    """Test getting recruiters."""
    print("🔍 Testing get recruiters...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/recruiter/get-recruiters", headers=headers)
        if response.status_code == 200:
            print("✅ Get recruiters successful")
            recruiters = response.json().get("data", [])
            print(f"   Found {len(recruiters)} recruiters")
            return recruiters[0].get("id") if recruiters else None
        else:
            print(f"❌ Get recruiters failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Get recruiters error: {e}")
        return None

def test_send_email(token, recruiter_id):
    """Test sending an email."""
    print("🔍 Testing send email...")
    email_data = {
        "recruiter_id": recruiter_id,
        "subject": "Test Application",
        "body": "This is a test email from the API.",
        "attachments": []
    }
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.post(f"{BASE_URL}/email/send-email", 
                               json=email_data, headers=headers)
        if response.status_code == 200:
            print("✅ Send email successful")
            return True
        else:
            print(f"❌ Send email failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Send email error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Starting API Tests...")
    print("=" * 50)
    
    # Test health check
    if not test_health_check():
        print("❌ Application is not running. Please start the server first.")
        return
    
    print()
    
    # Test signup
    token = test_signup()
    if not token:
        # Try login if signup failed (user might already exist)
        token = test_login()
    
    if not token:
        print("❌ Authentication failed. Cannot proceed with tests.")
        return
    
    print()
    
    # Test recruiter operations
    recruiter_id = test_add_recruiter(token)
    if not recruiter_id:
        # Try to get existing recruiter
        recruiter_id = test_get_recruiters(token)
    
    if recruiter_id:
        print()
        test_send_email(token, recruiter_id)
    
    print()
    print("=" * 50)
    print("🎉 API Tests completed!")
    print("📖 Visit http://localhost:8000/docs for interactive API documentation")

if __name__ == "__main__":
    main() 