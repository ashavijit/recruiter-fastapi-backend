from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from middleware.auth import get_current_user
from emailer.models import EmailRequest, FollowUpRequest, EmailResponse
from emailer.gmail_api import gmail_api
from recruiter.services import RecruiterService
from utils.response import success_response, error_response
from datetime import datetime

router = APIRouter(prefix="/email", tags=["Email"])
recruiter_service = RecruiterService()


@router.post("/send-email", response_model=EmailResponse)
async def send_email(
    email_request: EmailRequest,
    current_user: str = Depends(get_current_user)
):
    """Send an email to a recruiter using Gmail API."""
    try:
        # Get recruiter details
        recruiter = await recruiter_service.get_recruiter(email_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        # Send email using Gmail API
        result = await gmail_api.send_email(
            to_email=recruiter.email,
            subject=email_request.subject,
            body=email_request.body,
            attachments=email_request.attachments
        )
        
        if result['success']:
            # Log the email in contact log with Gmail message ID
            await recruiter_service.add_contact_log(
                email_request.recruiter_id,
                "email_sent",
                f"Email sent via Gmail API: {email_request.subject} (Message ID: {result['message_id']})",
                current_user
            )
            
            return success_response(
                data={
                    "email_id": result['message_id'],
                    "thread_id": result.get('thread_id'),
                    "sent_at": result['sent_at'],
                    "gmail_status": "sent"
                },
                message="Email sent successfully via Gmail API"
            )
        else:
            return error_response(message="Failed to send email", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to send email", details=str(e))


@router.post("/send-follow-up", response_model=EmailResponse)
async def send_follow_up(
    follow_up_request: FollowUpRequest,
    current_user: str = Depends(get_current_user)
):
    """Send a follow-up email to a recruiter using Gmail API."""
    try:
        # Get recruiter details
        recruiter = await recruiter_service.get_recruiter(follow_up_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        # Check if max follow-ups reached
        if recruiter.follow_ups_sent >= recruiter.max_follow_ups:
            return error_response(message="Maximum follow-ups reached for this recruiter")
        
        # Send follow-up email using Gmail API
        result = await gmail_api.send_follow_up_email(
            to_email=recruiter.email,
            recruiter_name=recruiter.name,
            custom_message=follow_up_request.custom_message
        )
        
        if result['success']:
            # Update follow-up status
            await recruiter_service.update_follow_up_status(follow_up_request.recruiter_id, current_user)
            
            # Log the follow-up in contact log with Gmail message ID
            await recruiter_service.add_contact_log(
                follow_up_request.recruiter_id,
                "follow_up_sent",
                f"Follow-up email sent via Gmail API (follow-up #{recruiter.follow_ups_sent + 1}, Message ID: {result['message_id']})",
                current_user
            )
            
            return success_response(
                data={
                    "email_id": result['message_id'],
                    "thread_id": result.get('thread_id'),
                    "sent_at": result['sent_at'],
                    "gmail_status": "sent",
                    "follow_up_number": recruiter.follow_ups_sent + 1
                },
                message="Follow-up email sent successfully via Gmail API"
            )
        else:
            return error_response(message="Failed to send follow-up email", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to send follow-up email", details=str(e))


@router.get("/email-status/{message_id}")
async def get_email_status(
    message_id: str,
    current_user: str = Depends(get_current_user)
):
    """Get the current status of an email sent via Gmail API."""
    try:
        result = await gmail_api.get_email_status(message_id)
        
        if result['success']:
            return success_response(
                data=result,
                message="Email status retrieved successfully"
            )
        else:
            return error_response(message="Failed to get email status", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to get email status", details=str(e))


@router.get("/email-thread/{thread_id}")
async def get_email_thread(
    thread_id: str,
    current_user: str = Depends(get_current_user)
):
    """Get all messages in an email thread (conversation)."""
    try:
        result = await gmail_api.get_email_thread(thread_id)
        
        if result['success']:
            return success_response(
                data=result,
                message="Email thread retrieved successfully"
            )
        else:
            return error_response(message="Failed to get email thread", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to get email thread", details=str(e))


@router.get("/search-emails")
async def search_emails(
    query: str = Query(..., description="Gmail search query (e.g., 'from:recruiter@company.com')"),
    max_results: int = Query(10, description="Maximum number of results to return"),
    current_user: str = Depends(get_current_user)
):
    """Search for emails using Gmail search syntax."""
    try:
        result = await gmail_api.search_emails(query, max_results)
        
        if result['success']:
            return success_response(
                data=result,
                message="Email search completed successfully"
            )
        else:
            return error_response(message="Failed to search emails", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to search emails", details=str(e)) 