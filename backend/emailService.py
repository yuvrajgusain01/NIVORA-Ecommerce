import os
import smtplib

from pathlib import Path
from dotenv import load_dotenv
from email.message import EmailMessage


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def send_reset_email(receiver_email: str, reset_link: str):

    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        raise ValueError("Email configuration is missing")

    message = EmailMessage()

    message["Subject"] = "Reset Your Password"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(f"""
Hello,

We received a request to reset your password.

Click the link below to reset your password:

{reset_link}

This link will expire in 15 minutes.

If you did not request this, ignore this email.
""")

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(message)