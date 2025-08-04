import requests
import json
import time
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000/api/v1"

def test_gmail_api():
    """Test the Gmail API integration."""
    
    print("Testing Gmail API Integration...")
    print("=" * 50)
    
    # Test data for recruiter
    test_recruiter = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "position": "Senior Developer",
        "company": "Tech Corp",
        "notes": "Great candidate for backend position",
        "follow_up_interval": 7,
        "max_follow_ups": 3
    }
    
    # Test data for email
    test_email = {
        "recruiter_id": "test_id",  # This will be replaced with actual ID
        "subject": "Test Email via Gmail API",
        "body": "This is a test email sent via Gmail API integration.",
        "attachments": []
    }
    
    # Test data for follow-up
    test_follow_up = {
        "recruiter_id": "test_id",  # This will be replaced with actual ID
        "custom_message": "This is a custom follow-up message via Gmail API."
    }
    
    # Step 1: Add a recruiter first
    print("1. Adding a test recruiter...")
    response = requests.post(f"{BASE_URL}/recruiter/add-recruiter", json=test_recruiter)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        recruiter_data = response.json()['data']
        recruiter_id = recruiter_data['id']
        print(f"Recruiter added with ID: {recruiter_id}")
        
        # Update test data with actual recruiter ID
        test_email["recruiter_id"] = recruiter_id
        test_follow_up["recruiter_id"] = recruiter_id
        
        print()
        
        # Step 2: Send an email
        print("2. Sending test email via Gmail API...")
        response = requests.post(f"{BASE_URL}/email/send-email", json=test_email)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            email_result = response.json()['data']
            message_id = email_result['email_id']
            thread_id = email_result['thread_id']
            print(f"Email sent successfully!")
            print(f"Message ID: {message_id}")
            print(f"Thread ID: {thread_id}")
            print(f"Sent at: {email_result['sent_at']}")
            
            print()
            
            # Step 3: Check email status
            print("3. Checking email status...")
            response = requests.get(f"{BASE_URL}/email/email-status/{message_id}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                status_result = response.json()['data']
                print(f"Email status: {status_result['status']}")
                print(f"Label IDs: {status_result['label_ids']}")
                print(f"Last checked: {status_result['last_checked']}")
            
            print()
            
            # Step 4: Get email thread
            print("4. Getting email thread...")
            response = requests.get(f"{BASE_URL}/email/email-thread/{thread_id}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                thread_result = response.json()['data']
                print(f"Thread contains {len(thread_result['messages'])} messages")
                for i, msg in enumerate(thread_result['messages']):
                    print(f"  Message {i+1}: {msg['subject']} (from: {msg['from_email']})")
            
            print()
            
            # Step 5: Send follow-up email
            print("5. Sending follow-up email...")
            response = requests.post(f"{BASE_URL}/email/send-follow-up", json=test_follow_up)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                follow_up_result = response.json()['data']
                follow_up_message_id = follow_up_result['email_id']
                print(f"Follow-up sent successfully!")
                print(f"Follow-up Message ID: {follow_up_message_id}")
                print(f"Follow-up number: {follow_up_result['follow_up_number']}")
            
            print()
            
            # Step 6: Search for emails
            print("6. Searching for emails...")
            search_query = f"to:{test_recruiter['email']}"
            response = requests.get(f"{BASE_URL}/email/search-emails?query={search_query}&max_results=5")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                search_result = response.json()['data']
                print(f"Found {search_result['total_results']} emails")
                for email in search_result['emails']:
                    print(f"  - {email['subject']} (from: {email['from_email']})")
            
            print()
            
            # Step 7: Get updated recruiter info
            print("7. Getting updated recruiter information...")
            response = requests.get(f"{BASE_URL}/recruiter/recruiter/{recruiter_id}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                recruiter_info = response.json()['data']
                print(f"Recruiter: {recruiter_info['name']}")
                print(f"Follow-ups sent: {recruiter_info['follow_ups_sent']}")
                print(f"Contact log entries: {len(recruiter_info['contact_log'])}")
                
                # Show recent contact log entries
                print("Recent contact log:")
                for entry in recruiter_info['contact_log'][-3:]:  # Last 3 entries
                    print(f"  - {entry['status']}: {entry['notes']} ({entry['timestamp']})")
        
        else:
            print(f"Failed to send email: {response.json()}")
    
    else:
        print(f"Failed to add recruiter: {response.json()}")
    
    print()
    print("Gmail API test completed!")

if __name__ == "__main__":
    test_gmail_api() 