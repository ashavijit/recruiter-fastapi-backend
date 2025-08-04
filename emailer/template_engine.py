import os
import re
from datetime import datetime
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, Template


class EmailTemplateEngine:
    
    def __init__(self):
        template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        self.default_vars = {
            'current_year': datetime.now().year,
            'company_name': 'Your Company Name',
            'footer_text': 'Thank you for your time and consideration.',
            'social_links': self._get_default_social_links()
        }
    
    def _get_default_social_links(self) -> str:
        return """
        <a href="https://linkedin.com/in/yourprofile">LinkedIn</a>
        <a href="https://github.com/yourprofile">GitHub</a>
        <a href="https://twitter.com/yourprofile">Twitter</a>
        """
    
    def render_template(
        self,
        template_name: str,
        variables: Dict[str, Any],
        subject: str = "Email"
    ) -> Dict[str, str]:
        try:
            template = self.env.get_template(template_name)
            
            template_vars = {**self.default_vars, **variables}
            template_vars['subject'] = subject
            
            html_content = template.render(**template_vars)
            
            text_content = self._html_to_text(html_content)
            
            return {
                'html': html_content,
                'text': text_content
            }
        
        except Exception as e:
            raise Exception(f"Error rendering template {template_name}: {str(e)}")
    
    def render_job_application(
        self,
        recruiter_name: str,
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
        linkedin_url: Optional[str] = None
    ) -> Dict[str, str]:
        variables = {
            'header_title': 'Job Application',
            'header_subtitle': f'Position: {position_title}',
            'recruiter_name': recruiter_name,
            'position_title': position_title,
            'company_name': company_name,
            'applicant_name': applicant_name,
            'applicant_title': applicant_title,
            'applicant_email': applicant_email,
            'applicant_phone': applicant_phone,
            'years_experience': years_experience,
            'field': field,
            'education': education,
            'location': location,
            'availability': availability,
            'key_skills': key_skills,
            'key_achievements': key_achievements,
            'motivation_statement': motivation_statement,
            'portfolio_url': portfolio_url,
            'linkedin_url': linkedin_url
        }
        
        subject = f"Job Application: {position_title} at {company_name}"
        return self.render_template('job_application.html', variables, subject)
    
    def render_follow_up(
        self,
        recruiter_name: str,
        position_title: str,
        company_name: str,
        applicant_name: str,
        applicant_title: str,
        applicant_email: str,
        applicant_phone: str,
        application_date: str,
        field: str,
        key_technologies: str,
        years_experience: int,
        key_skills: str,
        recent_achievement: str,
        resume_url: str,
        availability_update: Optional[str] = None
    ) -> Dict[str, str]:
        variables = {
            'header_title': 'Follow-up',
            'header_subtitle': f'Position: {position_title}',
            'recruiter_name': recruiter_name,
            'position_title': position_title,
            'company_name': company_name,
            'applicant_name': applicant_name,
            'applicant_title': applicant_title,
            'applicant_email': applicant_email,
            'applicant_phone': applicant_phone,
            'application_date': application_date,
            'field': field,
            'key_technologies': key_technologies,
            'years_experience': years_experience,
            'key_skills': key_skills,
            'recent_achievement': recent_achievement,
            'resume_url': resume_url,
            'availability_update': availability_update
        }
        
        subject = f"Follow-up: {position_title} at {company_name}"
        return self.render_template('follow_up.html', variables, subject)
    
    def render_networking(
        self,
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
    ) -> Dict[str, str]:
        variables = {
            'header_title': 'Networking Request',
            'header_subtitle': f'Type: {connection_type}',
            'contact_name': contact_name,
            'connection_type': connection_type,
            'industry': industry,
            'company_name': company_name,
            'current_situation': current_situation,
            'field_of_interest': field_of_interest,
            'sender_name': sender_name,
            'sender_title': sender_title,
            'sender_email': sender_email,
            'sender_phone': sender_phone,
            'years_experience': years_experience,
            'field': field,
            'current_focus': current_focus,
            'interests': interests,
            'discussion_topics': discussion_topics,
            'linkedin_url': linkedin_url,
            'calendar_link': calendar_link
        }
        
        subject = f"Networking Request: {connection_type}"
        return self.render_template('networking.html', variables, subject)
    
    def render_custom_template(
        self,
        template_name: str,
        variables: Dict[str, Any],
        subject: str
    ) -> Dict[str, str]:
        return self.render_template(template_name, variables, subject)
    
    def _html_to_text(self, html_content: str) -> str:
        text = re.sub(r'<[^>]+>', '', html_content)
        
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&quot;', '"')
        
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def get_available_templates(self) -> list:
        template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        templates = []
        
        for file in os.listdir(template_dir):
            if file.endswith('.html') and file != 'base_template.html':
                templates.append(file)
        
        return templates


template_engine = EmailTemplateEngine() 