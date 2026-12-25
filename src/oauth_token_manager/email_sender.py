"""The authorization email, sent through SendGrid."""
from html import escape

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail


def build_authorization_email(company_name, authorization_url):
    """Return the email's (subject, html)."""
    company, link = escape(company_name), escape(authorization_url)
    subject = f"Action Required: Authorize {company_name} to Access Your Account"
    html = f"""
    <p>Dear Client,</p>
    <p>To ensure uninterrupted syncing, please authorize {company} to securely access your account.</p>
    <p>
        <a href="{link}" style="background-color: #28a745; color: white; padding: 10px 15px;
           text-decoration: none; border-radius: 5px; font-weight: bold;">
            Click here to Authorize Now
        </a>
    </p>
    <p>This process will take only 2-3 minutes.</p>
    <p>Thank you,<br>{company} Team</p>
    """
    return subject, html


def send_email(api_key, sender, recipient, subject, html):
    SendGridAPIClient(api_key).send(
        Mail(from_email=sender, to_emails=recipient, subject=subject, html_content=html))
