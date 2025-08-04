import os
import base64
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import settings


class GmailServiceAccount:

    SCOPES = [
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
    def __init__(self, service_account_email: str = None):
        self.service = None
        self.service_account_email = service_account_email
        self._authenticate()
    
    def _authenticate(self):
        try:
            if not os.path.exists('service-account-key.json'):
                raise FileNotFoundError(
                    "service-account-key.json not found. Please download it from Google Cloud Console "
                    "and place it in the project root directory."
                )
            
            credentials = service_account.Credentials.from_service_account_file(
                'service-account-key.json',
                scopes=self.SCOPES
            )
            
            if self.service_account_email:
                credentials = credentials.with_subject(self.service_account_email)
            
            self.service = build('gmail', 'v1', credentials=credentials)
            
        except Exception as e:
            print(f"Authentication failed: {str(e)}")
            raise
    
    def create_message(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        message = MIMEMultipart()
        message['to'] = to_email
        message['subject'] = subject
        
        if html_body:
            text_part = MIMEText(body, 'plain')
            html_part = MIMEText(html_body, 'html')
            message.attach(text_part)
            message.attach(html_part)
        else:
            text_part = MIMEText(body, 'plain')
            message.attach(text_part)
        
        if attachments:
            for attachment_path in attachments:
                if os.path.exists(attachment_path):
                    with open(attachment_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {os.path.basename(attachment_path)}'
                    )
                    message.attach(part)
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        return {'raw': raw_message}
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        try:
            message = self.create_message(to_email, subject, body, html_body, attachments)
            
            sent_message = self.service.users().messages().send(
                userId='me',
                body=message
            ).execute()
            
            message_id = sent_message['id']
            message_details = self.service.users().messages().get(
                userId='me',
                id=message_id
            ).execute()
            
            return {
                'success': True,
                'message_id': message_id,
                'thread_id': sent_message.get('threadId'),
                'label_ids': message_details.get('labelIds', []),
                'snippet': message_details.get('snippet', ''),
                'internal_date': message_details.get('internalDate'),
                'sent_at': datetime.now().isoformat()
            }
        
        except HttpError as error:
            return {
                'success': False,
                'error': str(error),
                'error_code': error.resp.status if hasattr(error, 'resp') else None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    async def send_follow_up_email(
        self,
        to_email: str,
        recruiter_name: str,
        custom_message: Optional[str] = None
    ) -> Dict[str, Any]:
        subject = f"Follow-up: {recruiter_name}"
        
        default_message = f"""
        Dear {recruiter_name},
        
        I hope this email finds you well. I wanted to follow up on my previous application and express my continued interest in the opportunity.
        
        I would appreciate any updates on the status of my application or if there's anything additional you need from me.
        
        Thank you for your time and consideration.
        
        Best regards,
        [Your Name]
        """
        
        body = custom_message if custom_message else default_message
        
        return await self.send_email(to_email, subject, body)
    
    async def get_email_status(self, message_id: str) -> Dict[str, Any]:
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id
            ).execute()
            
            label_ids = message.get('labelIds', [])
            headers = message.get('payload', {}).get('headers', [])
            
            status = 'sent'
            if 'SENT' in label_ids:
                status = 'sent'
            elif 'INBOX' in label_ids:
                status = 'delivered'
            elif 'SPAM' in label_ids:
                status = 'spam'
            elif 'TRASH' in label_ids:
                status = 'deleted'
            
            to_email = None
            for header in headers:
                if header['name'].lower() == 'to':
                    to_email = header['value']
                    break
            
            return {
                'success': True,
                'message_id': message_id,
                'status': status,
                'label_ids': label_ids,
                'to_email': to_email,
                'snippet': message.get('snippet', ''),
                'internal_date': message.get('internalDate'),
                'last_checked': datetime.now().isoformat()
            }
        
        except HttpError as error:
            return {
                'success': False,
                'error': str(error),
                'error_code': error.resp.status if hasattr(error, 'resp') else None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    async def get_email_thread(self, thread_id: str) -> Dict[str, Any]:
        try:
            thread = self.service.users().threads().get(
                userId='me',
                id=thread_id
            ).execute()
            
            messages = thread.get('messages', [])
            thread_info = []
            
            for message in messages:
                headers = message.get('payload', {}).get('headers', [])
                from_email = None
                to_email = None
                subject = None
                
                for header in headers:
                    if header['name'].lower() == 'from':
                        from_email = header['value']
                    elif header['name'].lower() == 'to':
                        to_email = header['value']
                    elif header['name'].lower() == 'subject':
                        subject = header['value']
                
                thread_info.append({
                    'message_id': message['id'],
                    'from_email': from_email,
                    'to_email': to_email,
                    'subject': subject,
                    'snippet': message.get('snippet', ''),
                    'internal_date': message.get('internalDate'),
                    'label_ids': message.get('labelIds', [])
                })
            
            return {
                'success': True,
                'thread_id': thread_id,
                'messages': thread_info
            }
        
        except HttpError as error:
            return {
                'success': False,
                'error': str(error),
                'error_code': error.resp.status if hasattr(error, 'resp') else None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    async def search_emails(
        self,
        query: str,
        max_results: int = 10
    ) -> Dict[str, Any]:
        """Search for emails using Gmail search syntax."""
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            email_list = []
            
            for message in messages:
                message_details = self.service.users().messages().get(
                    userId='me',
                    id=message['id']
                ).execute()
                
                headers = message_details.get('payload', {}).get('headers', [])
                from_email = None
                subject = None
                
                for header in headers:
                    if header['name'].lower() == 'from':
                        from_email = header['value']
                    elif header['name'].lower() == 'subject':
                        subject = header['value']
                
                email_list.append({
                    'message_id': message['id'],
                    'thread_id': message.get('threadId'),
                    'from_email': from_email,
                    'subject': subject,
                    'snippet': message_details.get('snippet', ''),
                    'internal_date': message_details.get('internalDate'),
                    'label_ids': message_details.get('labelIds', [])
                })
            
            return {
                'success': True,
                'emails': email_list,
                'total_results': len(email_list)
            }
        
        except HttpError as error:
            return {
                'success': False,
                'error': str(error),
                'error_code': error.resp.status if hasattr(error, 'resp') else None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }



gmail_service_account = GmailServiceAccount() 