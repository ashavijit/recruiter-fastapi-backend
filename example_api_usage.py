#!/usr/bin/env python3

import requests
import json
from typing import Dict, Any


class EmailTemplateAPI:
    
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = None):
        self.base_url = base_url
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}" if api_key else None
        }
    
    def send_job_application(self, recruiter_id: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}/email/send-job-application"
        
        data = {
            "recruiter_id": recruiter_id,
            "position_title": kwargs.get("position_title", "Software Engineer"),
            "company_name": kwargs.get("company_name", "Tech Company"),
            "applicant_name": kwargs.get("applicant_name", "John Doe"),
            "applicant_title": kwargs.get("applicant_title", "Developer"),
            "applicant_email": kwargs.get("applicant_email", "john.doe@email.com"),
            "applicant_phone": kwargs.get("applicant_phone", "+1-555-0123"),
            "years_experience": kwargs.get("years_experience", 3),
            "field": kwargs.get("field", "Software Development"),
            "education": kwargs.get("education", "Bachelor's in Computer Science"),
            "location": kwargs.get("location", "San Francisco, CA"),
            "availability": kwargs.get("availability", "Immediate"),
            "key_skills": kwargs.get("key_skills", [
                {"name": "Python", "description": "Advanced"},
                {"name": "JavaScript", "description": "Intermediate"},
                {"name": "React", "description": "Advanced"}
            ]),
            "key_achievements": kwargs.get("key_achievements", [
                "Led development of web application serving 50K+ users",
                "Improved system performance by 30%",
                "Mentored 2 junior developers"
            ]),
            "motivation_statement": kwargs.get("motivation_statement", 
                "I'm excited about the opportunity to work on innovative projects and contribute to the team's success."),
            "portfolio_url": kwargs.get("portfolio_url"),
            "linkedin_url": kwargs.get("linkedin_url"),
            "attachments": kwargs.get("attachments", [])
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.json()
    
    def send_follow_up(self, recruiter_id: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}/email/send-follow-up"
        
        data = {
            "recruiter_id": recruiter_id,
            "custom_message": kwargs.get("custom_message"),
            "use_template": kwargs.get("use_template", True),
            "template_variables": {
                "position_title": kwargs.get("position_title", "Software Engineer"),
                "company_name": kwargs.get("company_name", "Tech Company"),
                "applicant_name": kwargs.get("applicant_name", "John Doe"),
                "applicant_title": kwargs.get("applicant_title", "Developer"),
                "applicant_email": kwargs.get("applicant_email", "john.doe@email.com"),
                "applicant_phone": kwargs.get("applicant_phone", "+1-555-0123"),
                "application_date": kwargs.get("application_date", "2024-01-15"),
                "field": kwargs.get("field", "Software Development"),
                "key_technologies": kwargs.get("key_technologies", "Python, JavaScript, React"),
                "years_experience": kwargs.get("years_experience", 3),
                "key_skills": kwargs.get("key_skills", "Full-stack development, Team collaboration"),
                "recent_achievement": kwargs.get("recent_achievement", "Successfully launched new feature"),
                "resume_url": kwargs.get("resume_url", "https://example.com/resume.pdf"),
                "availability_update": kwargs.get("availability_update")
            }
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.json()
    
    def send_networking(self, recruiter_id: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}/email/send-networking"
        
        data = {
            "recruiter_id": recruiter_id,
            "connection_type": kwargs.get("connection_type", "Industry Connection"),
            "industry": kwargs.get("industry", "Technology"),
            "company_name": kwargs.get("company_name", "Tech Company"),
            "current_situation": kwargs.get("current_situation", "seeking new opportunities"),
            "field_of_interest": kwargs.get("field_of_interest", "Software Development"),
            "sender_name": kwargs.get("sender_name", "John Doe"),
            "sender_title": kwargs.get("sender_title", "Software Engineer"),
            "sender_email": kwargs.get("sender_email", "john.doe@email.com"),
            "sender_phone": kwargs.get("sender_phone", "+1-555-0123"),
            "years_experience": kwargs.get("years_experience", 3),
            "field": kwargs.get("field", "Software Development"),
            "current_focus": kwargs.get("current_focus", "Full-stack development"),
            "interests": kwargs.get("interests", "AI, Machine Learning, Cloud Computing"),
            "discussion_topics": kwargs.get("discussion_topics", [
                "Industry trends and best practices",
                "Career development opportunities",
                "Technology stack recommendations"
            ]),
            "linkedin_url": kwargs.get("linkedin_url"),
            "calendar_link": kwargs.get("calendar_link")
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.json()
    
    def send_custom_template(self, recruiter_id: str, template_name: str, subject: str, template_variables: Dict[str, Any], attachments: list = None) -> Dict[str, Any]:
        url = f"{self.base_url}/email/send-custom-template"
        
        data = {
            "recruiter_id": recruiter_id,
            "template_name": template_name,
            "subject": subject,
            "template_variables": template_variables,
            "attachments": attachments or []
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.json()
    
    def get_templates(self) -> Dict[str, Any]:
        url = f"{self.base_url}/email/templates"
        response = requests.get(url, headers=self.headers)
        return response.json()
    
    def preview_template(self, template_name: str) -> Dict[str, Any]:
        url = f"{self.base_url}/email/preview-template/{template_name}"
        response = requests.get(url, headers=self.headers)
        return response.json()


def main():
    api_key="your_api_key_here"
    
    api = EmailTemplateAPI(
        base_url="http://localhost:8000/api/v1",
        api_key=api_key
    )
    
    recruiter_id = "your_recruiter_id_here"
    
    print("Example 1: Send Job Application")
    job_result = api.send_job_application(
        recruiter_id=recruiter_id,
        position_title="Senior Software Engineer",
        company_name="Tech Innovations Inc.",
        applicant_name="Alex Chen",
        applicant_title="Full Stack Developer",
        applicant_email="alex.chen@email.com",
        applicant_phone="+1-555-0123",
        years_experience=6,
        field="Software Development",
        education="Master's in Computer Science",
        location="New York, NY",
        availability="2 weeks notice",
        key_skills=[
            {"name": "Python", "description": "Expert level"},
            {"name": "React", "description": "Advanced"},
            {"name": "AWS", "description": "Intermediate"},
            {"name": "Docker", "description": "Advanced"}
        ],
        key_achievements=[
            "Led a team of 5 developers to build a microservices architecture",
            "Reduced application load time by 60% through optimization",
            "Implemented CI/CD pipeline that reduced deployment time by 80%",
            "Mentored 3 junior developers who were promoted within 1 year"
        ],
        motivation_statement="I'm passionate about building scalable solutions and excited about Tech Innovations' mission to revolutionize the industry through cutting-edge technology.",
        portfolio_url="https://alex-chen-portfolio.com",
        linkedin_url="https://linkedin.com/in/alexchen"
    )
    print(f"Job Application Result: {json.dumps(job_result, indent=2)}")
    
    print("\nExample 2: Send Follow-up")
    follow_up_result = api.send_follow_up(
        recruiter_id=recruiter_id,
        custom_message="I wanted to follow up on my application and express my continued interest in the opportunity.",
        position_title="Senior Software Engineer",
        company_name="Tech Innovations Inc.",
        applicant_name="Alex Chen",
        applicant_title="Full Stack Developer",
        application_date="2024-01-20",
        key_technologies="Python, React, AWS, Docker, Kubernetes",
        years_experience=6,
        key_skills="Full-stack development, Team leadership, System architecture",
        recent_achievement="Successfully migrated legacy system to microservices architecture",
        resume_url="https://alex-chen-portfolio.com/resume.pdf",
        availability_update="I'm available for immediate start and can begin within 2 weeks."
    )
    print(f"Follow-up Result: {json.dumps(follow_up_result, indent=2)}")
    
    print("\nExample 3: Send Networking Email")
    networking_result = api.send_networking(
        recruiter_id=recruiter_id,
        connection_type="Industry Connection",
        industry="Technology",
        company_name="Innovation Labs",
        current_situation="seeking career advancement opportunities",
        field_of_interest="AI/ML and Data Science",
        sender_name="Alex Chen",
        sender_title="Software Engineer",
        sender_email="alex.chen@email.com",
        sender_phone="+1-555-0123",
        years_experience=6,
        field="Software Development",
        current_focus="Machine Learning and Data Engineering",
        interests="AI, Data Science, Cloud Computing, Open Source",
        discussion_topics=[
            "Industry trends in AI/ML and data science",
            "Career advice for transitioning to AI-focused roles",
            "Best practices for building scalable ML systems",
            "Potential collaboration opportunities on open-source projects"
        ],
        linkedin_url="https://linkedin.com/in/alexchen",
        calendar_link="https://calendly.com/alexchen/coffee-chat"
    )
    print(f"Networking Result: {json.dumps(networking_result, indent=2)}")
    
    print("\nExample 4: Get Available Templates")
    templates_result = api.get_templates()
    print(f"Available Templates: {json.dumps(templates_result, indent=2)}")
    
    print("\nExample 5: Preview Template")
    preview_result = api.preview_template("job_application.html")
    print(f"Template Preview: {json.dumps(preview_result, indent=2)}")


if __name__ == "__main__":
    main() 