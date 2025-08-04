import os
import base64
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import settings


class GmailAPI:

    SCOPES = [
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
    def __init__(self):
        self.service = None
        self.credentials = None
        self._authenticate()
    
    def _authenticate(self):
        creds = None
        
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    raise FileNotFoundError(
                        "credentials.json not found. Please download it from Google Cloud Console "
                        "and place it in the project root directory."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.credentials = creds
        self.service = build('gmail', 'v1', credentials=creds)
    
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
        custom_message: Optional[str] = None,
        template_variables: Optional[Dict[str, Any]] = None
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
        
        html_body = None
        if template_variables:
            try:
                from emailer.template_engine import template_engine
                rendered = template_engine.render_follow_up(
                    recruiter_name=recruiter_name,
                    position_title=template_variables.get('position_title', 'Position'),
                    company_name=template_variables.get('company_name', 'Company'),
                    applicant_name=template_variables.get('applicant_name', 'Applicant'),
                    applicant_title=template_variables.get('applicant_title', ''),
                    applicant_email=template_variables.get('applicant_email', ''),
                    applicant_phone=template_variables.get('applicant_phone', ''),
                    application_date=template_variables.get('application_date', 'recently'),
                    field=template_variables.get('field', ''),
                    key_technologies=template_variables.get('key_technologies', ''),
                    years_experience=template_variables.get('years_experience', 0),
                    key_skills=template_variables.get('key_skills', ''),
                    recent_achievement=template_variables.get('recent_achievement', ''),
                    resume_url=template_variables.get('resume_url', ''),
                    availability_update=template_variables.get('availability_update')
                )
                html_body = rendered['html']
                body = rendered['text']
            except Exception as e:
                pass
        
        return await self.send_email(to_email, subject, body, html_body)
    
    async def send_job_application_email(
        self,
        to_email: str,
        position_title: str,
        company_name: str,
        applicant_name: str,
        applicant_title: str,
        applicant_email: str,
        applicant_phone: str,
        years_experience: int,
        field: str,
        education: str,
        location: str,
        availability: str,
        key_skills: list,
        key_achievements: list,
        motivation_statement: str,
        portfolio_url: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        attachments: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        try:
            from emailer.template_engine import template_engine
            
            rendered = template_engine.render_job_application(
                recruiter_name="Hiring Manager", 
                position_title=position_title,
                company_name=company_name,
                applicant_name=applicant_name,
                applicant_title=applicant_title,
                applicant_email=applicant_email,
                applicant_phone=applicant_phone,
                years_experience=years_experience,
                field=field,
                education=education,
                location=location,
                availability=availability,
                key_skills=key_skills,
                key_achievements=key_achievements,
                motivation_statement=motivation_statement,
                portfolio_url=portfolio_url,
                linkedin_url=linkedin_url
            )
            
            subject = f"Job Application: {position_title} at {company_name}"
            
            return await self.send_email(
                to_email=to_email,
                subject=subject,
                body=rendered['text'],
                html_body=rendered['html'],
                attachments=attachments
            )
        
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to send job application email: {str(e)}"
            }
    
    async def send_networking_email(
        self,
        to_email: str,
        contact_name: str,
        connection_type: str,
        industry: str,
        company_name: str,
        current_situation: str,
        field_of_interest: str,
        sender_name: str,
        sender_title: str,
        sender_email: str,
        sender_phone: str,
        years_experience: int,
        field: str,
        current_focus: str,
        interests: str,
        discussion_topics: list,
        linkedin_url: Optional[str] = None,
        calendar_link: Optional[str] = None
    ) -> Dict[str, Any]:
        try:
            from emailer.template_engine import template_engine
            
            rendered = template_engine.render_networking(
                contact_name=contact_name,
                connection_type=connection_type,
                industry=industry,
                company_name=company_name,
                current_situation=current_situation,
                field_of_interest=field_of_interest,
                sender_name=sender_name,
                sender_title=sender_title,
                sender_email=sender_email,
                sender_phone=sender_phone,
                years_experience=years_experience,
                field=field,
                current_focus=current_focus,
                interests=interests,
                discussion_topics=discussion_topics,
                linkedin_url=linkedin_url,
                calendar_link=calendar_link
            )
            
            subject = f"Networking Request: {connection_type}"
            
            return await self.send_email(
                to_email=to_email,
                subject=subject,
                body=rendered['text'],
                html_body=rendered['html']
            )
        
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to send networking email: {str(e)}"
            }
    
    async def send_custom_template_email(
        self,
        to_email: str,
        template_name: str,
        subject: str,
        template_variables: Dict[str, Any],
        attachments: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        try:
            from emailer.template_engine import template_engine
            
            rendered = template_engine.render_custom_template(
                template_name=template_name,
                variables=template_variables,
                subject=subject
            )
            
            return await self.send_email(
                to_email=to_email,
                subject=subject,
                body=rendered['text'],
                html_body=rendered['html'],
                attachments=attachments
            )
        
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to send custom template email: {str(e)}"
            }
    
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


gmail_api = GmailAPI() 