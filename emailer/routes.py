from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List
from emailer.models import (
    EmailRequest, FollowUpRequest, JobApplicationRequest, 
    NetworkingRequest, CustomTemplateRequest, EmailResponse, TemplateInfo
)
from emailer.gmail_api import gmail_api
from emailer.template_engine import template_engine
from recruiter.services import recruiter_service
from middleware.auth import get_current_user
from utils.response import success_response, error_response

router = APIRouter(prefix="/email", tags=["Email Management"])


@router.post("/send-email", response_model=EmailResponse)
async def send_email(
    email_request: EmailRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        recruiter = await recruiter_service.get_recruiter(email_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        if email_request.use_template and email_request.template_name:
            try:
                rendered = template_engine.render_custom_template(
                    template_name=email_request.template_name,
                    variables=email_request.template_variables or {},
                    subject=email_request.subject
                )
                html_body = rendered['html']
                body = rendered['text']
            except Exception as e:
                return error_response(message="Failed to render template", details=str(e))
        else:
            html_body = email_request.html_body
            body = email_request.body
        
        result = await gmail_api.send_email(
            to_email=recruiter.email,
            subject=email_request.subject,
            body=body,
            html_body=html_body,
            attachments=email_request.attachments
        )
        
        if result['success']:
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
    try:
        recruiter = await recruiter_service.get_recruiter(follow_up_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        if recruiter.follow_ups_sent >= recruiter.max_follow_ups:
            return error_response(message="Maximum follow-ups reached for this recruiter")
        
        result = await gmail_api.send_follow_up_email(
            to_email=recruiter.email,
            recruiter_name=recruiter.name,
            custom_message=follow_up_request.custom_message,
            template_variables=follow_up_request.template_variables
        )
        
        if result['success']:
            await recruiter_service.update_follow_up_status(follow_up_request.recruiter_id, current_user)
            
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
    try:
        result = await gmail_api.get_email_status(message_id)
        if result['success']:
            return success_response(data=result, message="Email status retrieved successfully")
        else:
            return error_response(message="Failed to get email status", details=result.get('error'))
    except Exception as e:
        return error_response(message="Failed to get email status", details=str(e))


@router.get("/email-thread/{thread_id}")
async def get_email_thread(
    thread_id: str,
    current_user: str = Depends(get_current_user)
):
    try:
        result = await gmail_api.get_email_thread(thread_id)
        if result['success']:
            return success_response(data=result, message="Email thread retrieved successfully")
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
    try:
        result = await gmail_api.search_emails(query, max_results)
        if result['success']:
            return success_response(data=result, message="Email search completed successfully")
        else:
            return error_response(message="Failed to search emails", details=result.get('error'))
    except Exception as e:
        return error_response(message="Failed to search emails", details=str(e))


@router.post("/send-job-application", response_model=EmailResponse)
async def send_job_application(
    job_request: JobApplicationRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        recruiter = await recruiter_service.get_recruiter(job_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        result = await gmail_api.send_job_application_email(
            to_email=recruiter.email,
            position_title=job_request.position_title,
            company_name=job_request.company_name,
            applicant_name=job_request.applicant_name,
            applicant_title=job_request.applicant_title,
            applicant_email=job_request.applicant_email,
            applicant_phone=job_request.applicant_phone,
            years_experience=job_request.years_experience,
            field=job_request.field,
            education=job_request.education,
            location=job_request.location,
            availability=job_request.availability,
            key_skills=job_request.key_skills,
            key_achievements=job_request.key_achievements,
            motivation_statement=job_request.motivation_statement,
            portfolio_url=job_request.portfolio_url,
            linkedin_url=job_request.linkedin_url,
            attachments=job_request.attachments
        )
        
        if result['success']:
            await recruiter_service.add_contact_log(
                job_request.recruiter_id,
                "job_application_sent",
                f"Job application sent via Gmail API: {job_request.position_title} at {job_request.company_name} (Message ID: {result['message_id']})",
                current_user
            )
            
            return success_response(
                data={
                    "email_id": result['message_id'],
                    "thread_id": result.get('thread_id'),
                    "sent_at": result['sent_at'],
                    "gmail_status": "sent"
                },
                message="Job application sent successfully via Gmail API"
            )
        else:
            return error_response(message="Failed to send job application", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to send job application", details=str(e))


@router.post("/send-networking", response_model=EmailResponse)
async def send_networking_email(
    networking_request: NetworkingRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        recruiter = await recruiter_service.get_recruiter(networking_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        result = await gmail_api.send_networking_email(
            to_email=recruiter.email,
            contact_name=recruiter.name,
            connection_type=networking_request.connection_type,
            industry=networking_request.industry,
            company_name=networking_request.company_name,
            current_situation=networking_request.current_situation,
            field_of_interest=networking_request.field_of_interest,
            sender_name=networking_request.sender_name,
            sender_title=networking_request.sender_title,
            sender_email=networking_request.sender_email,
            sender_phone=networking_request.sender_phone,
            years_experience=networking_request.years_experience,
            field=networking_request.field,
            current_focus=networking_request.current_focus,
            interests=networking_request.interests,
            discussion_topics=networking_request.discussion_topics,
            linkedin_url=networking_request.linkedin_url,
            calendar_link=networking_request.calendar_link
        )
        
        if result['success']:
            await recruiter_service.add_contact_log(
                networking_request.recruiter_id,
                "networking_email_sent",
                f"Networking email sent via Gmail API: {networking_request.connection_type} (Message ID: {result['message_id']})",
                current_user
            )
            
            return success_response(
                data={
                    "email_id": result['message_id'],
                    "thread_id": result.get('thread_id'),
                    "sent_at": result['sent_at'],
                    "gmail_status": "sent"
                },
                message="Networking email sent successfully via Gmail API"
            )
        else:
            return error_response(message="Failed to send networking email", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to send networking email", details=str(e))


@router.post("/send-custom-template", response_model=EmailResponse)
async def send_custom_template_email(
    template_request: CustomTemplateRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        recruiter = await recruiter_service.get_recruiter(template_request.recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        result = await gmail_api.send_custom_template_email(
            to_email=recruiter.email,
            template_name=template_request.template_name,
            subject=template_request.subject,
            template_variables=template_request.template_variables,
            attachments=template_request.attachments
        )
        
        if result['success']:
            await recruiter_service.add_contact_log(
                template_request.recruiter_id,
                "custom_template_sent",
                f"Custom template email sent via Gmail API: {template_request.template_name} (Message ID: {result['message_id']})",
                current_user
            )
            
            return success_response(
                data={
                    "email_id": result['message_id'],
                    "thread_id": result.get('thread_id'),
                    "sent_at": result['sent_at'],
                    "gmail_status": "sent"
                },
                message="Custom template email sent successfully via Gmail API"
            )
        else:
            return error_response(message="Failed to send custom template email", details=result.get('error'))
    
    except Exception as e:
        return error_response(message="Failed to send custom template email", details=str(e))


@router.get("/templates", response_model=list[TemplateInfo])
async def get_available_templates(
    current_user: str = Depends(get_current_user)
):
    try:
        templates = [
            TemplateInfo(
                name="job_application.html",
                description="Professional job application email template",
                required_variables=[
                    "recruiter_name", "position_title", "company_name", "applicant_name",
                    "applicant_title", "applicant_email", "applicant_phone", "years_experience",
                    "field", "education", "location", "availability", "key_skills",
                    "key_achievements", "motivation_statement"
                ],
                optional_variables=["portfolio_url", "linkedin_url"]
            ),
            TemplateInfo(
                name="follow_up.html",
                description="Follow-up email template for job applications",
                required_variables=[
                    "recruiter_name", "position_title", "company_name", "applicant_name",
                    "applicant_title", "applicant_email", "applicant_phone", "application_date",
                    "field", "key_technologies", "years_experience", "key_skills",
                    "recent_achievement", "resume_url"
                ],
                optional_variables=["availability_update"]
            ),
            TemplateInfo(
                name="networking.html",
                description="Professional networking email template",
                required_variables=[
                    "contact_name", "connection_type", "industry", "company_name",
                    "current_situation", "field_of_interest", "sender_name", "sender_title",
                    "sender_email", "sender_phone", "years_experience", "field",
                    "current_focus", "interests", "discussion_topics"
                ],
                optional_variables=["linkedin_url", "calendar_link"]
            )
        ]
        
        return success_response(data=templates, message="Available templates retrieved successfully")
    
    except Exception as e:
        return error_response(message="Failed to get available templates", details=str(e))


@router.get("/preview-template/{template_name}")
async def preview_template(
    template_name: str,
    current_user: str = Depends(get_current_user)
):
    try:
        sample_data = {
            "recruiter_name": "John Smith",
            "position_title": "Senior Software Engineer",
            "company_name": "Tech Corp",
            "applicant_name": "Jane Doe",
            "applicant_title": "Software Developer",
            "applicant_email": "jane.doe@email.com",
            "applicant_phone": "+1-555-0123",
            "years_experience": 5,
            "field": "Software Development",
            "education": "Bachelor's in Computer Science",
            "location": "San Francisco, CA",
            "availability": "Immediately available",
            "key_skills": [
                {"skill": "Python", "level": "Advanced"},
                {"skill": "JavaScript", "level": "Intermediate"},
                {"skill": "React", "level": "Advanced"}
            ],
            "key_achievements": [
                "Led development of a microservices architecture",
                "Improved application performance by 40%",
                "Mentored 3 junior developers"
            ],
            "motivation_statement": "I am passionate about creating scalable software solutions and contributing to innovative projects.",
            "portfolio_url": "https://jane-doe-portfolio.com",
            "linkedin_url": "https://linkedin.com/in/janedoe",
            "application_date": "2024-01-15",
            "key_technologies": "Python, JavaScript, React, Node.js, PostgreSQL",
            "recent_achievement": "Successfully delivered a major feature ahead of schedule",
            "resume_url": "https://example.com/resume.pdf",
            "connection_type": "Professional Networking",
            "industry": "Technology",
            "current_situation": "Currently working as a software developer",
            "field_of_interest": "Machine Learning and AI",
            "sender_name": "Jane Doe",
            "sender_title": "Software Developer",
            "sender_email": "jane.doe@email.com",
            "sender_phone": "+1-555-0123",
            "current_focus": "Full-stack development and system architecture",
            "interests": "Machine learning, cloud computing, and open source projects",
            "discussion_topics": [
                "Industry trends in AI and ML",
                "Best practices for scalable architecture",
                "Career development opportunities"
            ]
        }
        
        rendered = template_engine.render_custom_template(
            template_name=template_name,
            variables=sample_data,
            subject="Template Preview"
        )
        
        return success_response(
            data={
                "template_name": template_name,
                "html_preview": rendered['html'],
                "text_preview": rendered['text']
            },
            message="Template preview generated successfully"
        )
    
    except Exception as e:
        return error_response(message="Failed to generate template preview", details=str(e))