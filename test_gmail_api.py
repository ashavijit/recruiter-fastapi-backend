import requests
import json
import time

API_BASE_URL = "http://localhost:8000/api/v1"

def test_gmail_api():
    headers = {
        "Content-Type": "application/json"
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
    
    test_email = {
        "recruiter_id": "test_id",
        "subject": "Test Email via Gmail API",
        "body": "This is a test email sent via the Gmail API integration.",
        "html_body": "<h1>Test Email</h1><p>This is a test email sent via the Gmail API integration.</p>"
    }
    
    test_follow_up = {
        "recruiter_id": "test_id",
        "custom_message": "This is a custom follow-up message for testing."
    }
    
    print("Testing Gmail API Integration...")
    
    print("\nStep 1: Add a recruiter first")
    response = requests.post(f"{API_BASE_URL}/recruiter/add-recruiter", 
                           json=test_recruiter, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        recruiter_data = response.json()
        recruiter_id = recruiter_data['data']['id']
        print(f"Recruiter ID: {recruiter_id}")
        
        test_email["recruiter_id"] = recruiter_id
        test_follow_up["recruiter_id"] = recruiter_id
        
        print("\nStep 2: Send an email")
        response = requests.post(f"{API_BASE_URL}/email/send-email", 
                               json=test_email, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            email_data = response.json()
            message_id = email_data['data']['email_id']
            thread_id = email_data['data']['thread_id']
            
            print(f"Message ID: {message_id}")
            print(f"Thread ID: {thread_id}")
            
            print("\nStep 3: Check email status")
            response = requests.get(f"{API_BASE_URL}/email/email-status/{message_id}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nStep 4: Get email thread")
            response = requests.get(f"{API_BASE_URL}/email/email-thread/{thread_id}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nStep 5: Send follow-up email")
            response = requests.post(f"{API_BASE_URL}/email/send-follow-up", 
                                   json=test_follow_up, headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nStep 6: Search for emails")
            search_query = f"from:{test_recruiter['email']}"
            response = requests.get(f"{API_BASE_URL}/email/search-emails?query={search_query}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            
            print("\nStep 7: Get updated recruiter info")
            response = requests.get(f"{API_BASE_URL}/recruiter/recruiter/{recruiter_id}", 
                                  headers=headers)
            print(f"Status: {response.status_code}")
            recruiter_info = response.json()
            print(f"Recruiter: {recruiter_info['data']['name']}")
            print(f"Follow-ups sent: {recruiter_info['data']['follow_ups_sent']}")
            
            print("\nRecent contact log entries:")
            for entry in recruiter_info['data']['contact_log'][-3:]:
                print(f"  - {entry['timestamp']}: {entry['status']} - {entry['notes']}")
    
    else:
        print("Failed to add recruiter. Cannot proceed with email tests.")

if __name__ == "__main__":
    test_gmail_api() 