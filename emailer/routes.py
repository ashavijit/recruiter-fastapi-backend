from fastapi import APIRouter, Depends, HTTPException, status
from middleware.auth import get_current_user
from emailer.models import EmailRequest, FollowUpRequest, EmailResponse
from emailer.utils import email_sender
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
    """Send an email to a recruiter."""
    try:
        # Get recruiter details
        recruiter = await recruiter_service.get_recruiter(email_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        # Send email
        success = await email_sender.send_email(
            to_email=recruiter.email,
            subject=email_request.subject,
            body=email_request.body,
            attachments=email_request.attachments
        )
        
        if success:
            # Log the email in contact log
            await recruiter_service.add_contact_log(
                email_request.recruiter_id,
                "email_sent",
                f"Email sent: {email_request.subject}",
                current_user
            )
            
            return success_response(
                data={"email_id": f"email_{recruiter.id}_{datetime.utcnow().timestamp()}"},
                message="Email sent successfully"
            )
        else:
            return error_response(message="Failed to send email")
    
    except Exception as e:
        return error_response(message="Failed to send email", details=str(e))


@router.post("/send-follow-up", response_model=EmailResponse)
async def send_follow_up(
    follow_up_request: FollowUpRequest,
    current_user: str = Depends(get_current_user)
):
    """Send a follow-up email to a recruiter."""
    try:
        # Get recruiter details
        recruiter = await recruiter_service.get_recruiter(follow_up_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        # Check if max follow-ups reached
        if recruiter.follow_ups_sent >= recruiter.max_follow_ups:
            return error_response(message="Maximum follow-ups reached for this recruiter")
        
        # Send follow-up email
        success = await email_sender.send_follow_up_email(
            to_email=recruiter.email,
            recruiter_name=recruiter.name,
            custom_message=follow_up_request.custom_message
        )
        
        if success:
            # Update follow-up status
            await recruiter_service.update_follow_up_status(follow_up_request.recruiter_id, current_user)
            
            # Log the follow-up in contact log
            await recruiter_service.add_contact_log(
                follow_up_request.recruiter_id,
                "follow_up_sent",
                f"Follow-up email sent (follow-up #{recruiter.follow_ups_sent + 1})",
                current_user
            )
            
            return success_response(
                data={"email_id": f"followup_{recruiter.id}_{datetime.utcnow().timestamp()}"},
                message="Follow-up email sent successfully"
            )
        else:
            return error_response(message="Failed to send follow-up email")
    
    except Exception as e:
        return error_response(message="Failed to send follow-up email", details=str(e)) 