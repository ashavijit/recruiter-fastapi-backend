#!/usr/bin/env python3

import requests
import json
import time

API_BASE_URL = "http://localhost:8000/api/v1"

def test_api():
    headers = {
        "Content-Type": "application/json"
    }
    
    test_user = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    test_recruiter = {
        "name": "John Smith",
        "email": "john.smith@techcorp.com",
        "position": "Senior Recruiter",
        "company": "Tech Corp",
        "notes": "Interested in Python developers",
        "follow_up_interval": 7,
        "max_follow_ups": 3
    }
    
    print("Testing FastAPI Backend...")
    
    print("\nTest health check")
    response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    print("\nTest signup")
    response = requests.post(f"{API_BASE_URL}/auth/signup", json=test_user, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code != 200:
        print("Try login if signup failed (user might already exist)")
        response = requests.post(f"{API_BASE_URL}/auth/login", json=test_user, headers=headers)
        print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        auth_data = response.json()
        access_token = auth_data['access_token']
        headers["Authorization"] = f"Bearer {access_token}"
        
        print(f"Access token: {access_token[:20]}...")
        
        print("\nTest recruiter operations")
        print("Try to get existing recruiter")
        response = requests.get(f"{API_BASE_URL}/recruiter/get-recruiters", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        print("\nAdd new recruiter")
        response = requests.post(f"{API_BASE_URL}/recruiter/add-recruiter", 
                               json=test_recruiter, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            recruiter_data = response.json()
            recruiter_id = recruiter_data['data']['id']
            
            print(f"\nGet specific recruiter: {recruiter_id}")
            response = requests.get(f"{API_BASE_URL}/recruiter/recruiter/{recruiter_id}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nUpdate recruiter")
            update_data = {
                "notes": "Updated notes - very interested in Python developers"
            }
            response = requests.put(f"{API_BASE_URL}/recruiter/update-recruiter/{recruiter_id}", 
                                  json=update_data, headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nTest email functionality")
            test_email = {
                "recruiter_id": recruiter_id,
                "subject": "Test Email",
                "body": "This is a test email from the API.",
                "html_body": "<h1>Test Email</h1><p>This is a test email from the API.</p>"
            }
            
            response = requests.post(f"{API_BASE_URL}/email/send-email", 
                                   json=test_email, headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nTest follow-up email")
            follow_up_data = {
                "recruiter_id": recruiter_id,
                "custom_message": "This is a custom follow-up message."
            }
            
            response = requests.post(f"{API_BASE_URL}/email/send-follow-up", 
                                   json=follow_up_data, headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nGet updated recruiter info")
            response = requests.get(f"{API_BASE_URL}/recruiter/recruiter/{recruiter_id}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            recruiter_info = response.json()
            print(f"Recruiter: {recruiter_info['data']['name']}")
            print(f"Follow-ups sent: {recruiter_info['data']['follow_ups_sent']}")
            print(f"Contact log entries: {len(recruiter_info['data']['contact_log'])}")
            
            print("\nRecent contact log:")
            for entry in recruiter_info['data']['contact_log'][-3:]:
                print(f"  - {entry['timestamp']}: {entry['status']} - {entry['notes']}")
            
            print("\nTest template functionality")
            response = requests.get(f"{API_BASE_URL}/email/templates", headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nTest template preview")
            response = requests.get(f"{API_BASE_URL}/email/preview-template/job_application.html", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
    
    else:
        print("Authentication failed. Cannot proceed with other tests.")

if __name__ == "__main__":
    test_api() 