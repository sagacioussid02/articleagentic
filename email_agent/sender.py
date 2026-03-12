"""
Email Agent - Format and send emails via SendGrid.

Provides:
- Subject line generation
- HTML email conversion
- SendGrid email delivery
- Email Manager orchestrator
"""

import os
import sendgrid
from typing import Dict
from sendgrid.helpers.mail import Mail, Email, To, Content

from agents import Agent, function_tool
from config.models import Models
from config import prompts


@function_tool
def send_html_email(subject: str, html_body: str) -> Dict[str, str]:
    """
    Send an HTML email via SendGrid.
    
    Args:
        subject: Email subject line
        html_body: HTML-formatted email body
        
    Returns:
        Dict with status and message
    """
    try:
        sendgrid_api_key = os.environ.get('SENDGRID_API_KEY')
        
        # Check if SendGrid API key is set
        if not sendgrid_api_key:
            print("⚠️  ERROR: SENDGRID_API_KEY not set in environment variables")
            return {"status": "error", "message": "SENDGRID_API_KEY not configured"}
        
        # Email configuration
        from_email_addr = os.environ.get('FROM_EMAIL', "siddharthuncc@gmail.com")
        to_email_addr = os.environ.get('TO_EMAIL', "siddharthuncc@gmail.com")
        
        print(f"📧 Preparing to send email...")
        print(f"   From: {from_email_addr}")
        print(f"   To: {to_email_addr}")
        print(f"   Subject: {subject[:50]}...")
        
        sg = sendgrid.SendGridAPIClient(api_key=sendgrid_api_key)
        from_email = Email(from_email_addr)
        to_email = To(to_email_addr)
        content = Content("text/html", html_body)
        mail = Mail(from_email, to_email, subject, content).get()
        
        response = sg.client.mail.send.post(request_body=mail)
        print(f"✓ Email sent successfully! Status Code: {response.status_code}")
        return {"status": "success", "message": f"Email sent with status {response.status_code}"}
        
    except Exception as e:
        error_msg = str(e)
        print(f"✗ Error sending email: {error_msg}")
        
        # Provide helpful error diagnosis
        if "403" in error_msg or "Forbidden" in error_msg:
            print("\n🔴 ERROR 403 - FORBIDDEN")
            print("   Check SendGrid API key permissions")
        elif "401" in error_msg:
            print("\n🔴 ERROR 401 - UNAUTHORIZED")
            print("   Invalid or expired SendGrid API key")
        
        return {"status": "error", "message": error_msg}


def create_email_manager(email_tools=None):
    """
    Create the Email Manager agent.
    
    This agent handles:
    - Subject line generation
    - HTML conversion
    - Email delivery via SendGrid
    
    Args:
        email_tools: List of tools (subject_writer, html_converter, send_html_email)
        
    Returns:
        Agent configured as Email Manager
    """
    
    # Create sub-agents for formatting
    subject_writer = Agent(
        name="Email Subject Writer",
        instructions=prompts.SUBJECT_WRITER_INSTRUCTIONS,
        model=Models.gpt_4o_mini
    )
    
    html_converter = Agent(
        name="HTML Email Converter",
        instructions=prompts.HTML_CONVERTER_INSTRUCTIONS,
        model=Models.gpt_4o_mini
    )
    
    # Convert to tools
    subject_tool = subject_writer.as_tool(
        tool_name="subject_writer",
        tool_description="Write a subject for an email that is likely to get a response"
    )
    
    html_tool = html_converter.as_tool(
        tool_name="html_converter",
        tool_description="Convert text/markdown email body to HTML"
    )
    
    # Create tools list
    if not email_tools:
        email_tools = [subject_tool, html_tool, send_html_email]
    
    # Create the email manager agent
    emailer = Agent(
        name="Email Manager",
        instructions=prompts.EMAILER_INSTRUCTIONS,
        tools=email_tools,
        model=Models.gpt_4o_mini,
        handoff_description="Convert an email to HTML and send it"
    )
    
    return emailer


# Module-level instance
email_manager = create_email_manager()
