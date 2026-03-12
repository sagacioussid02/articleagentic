"""Email Agent package - Format and send emails via SendGrid"""

from .sender import send_html_email, email_manager, create_email_manager

__all__ = [
    "send_html_email",
    "email_manager",
    "create_email_manager",
]
