import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional
from config import settings
import os


class EmailSender:
    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.email_from = settings.email_from
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        attachments: Optional[List[str]] = None,
        html_body: Optional[str] = None
    ) -> bool:
        """Send an email with optional attachments."""
        try:
            # Create message
            message = MIMEMultipart()
            message["From"] = self.email_from
            message["To"] = to_email
            message["Subject"] = subject
            
            # Add body
            if html_body:
                message.attach(MIMEText(html_body, "html"))
            else:
                message.attach(MIMEText(body, "plain"))
            
            # Add attachments
            if attachments:
                for attachment_path in attachments:
                    if os.path.exists(attachment_path):
                        with open(attachment_path, "rb") as attachment:
                            part = MIMEBase("application", "octet-stream")
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {os.path.basename(attachment_path)}"
                        )
                        message.attach(part)
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_username,
                password=self.smtp_password,
                use_tls=True
            )
            
            return True
        
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
    
    async def send_follow_up_email(
        self,
        to_email: str,
        recruiter_name: str,
        custom_message: Optional[str] = None
    ) -> bool:
        """Send a follow-up email to a recruiter."""
        subject = f"Follow-up: {recruiter_name}"
        
        # Default follow-up message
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


# Global email sender instance
email_sender = EmailSender() 