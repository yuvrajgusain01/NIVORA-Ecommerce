
import os
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv
from smtplib import SMTPException

from ecommerce_02.backend.celery_config import celery_app

# Load ecommerce_02/.env
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


@celery_app.task(
    bind=True,
    name="ecommerce_02.backend.tasks.email_tasks.send_order_confirmation_email_task",
    autoretry_for=(SMTPException, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_order_confirmation_email_task(
    self,
    to_email: str,
    user_name: str,
    order_number: str,
    total_amount: float,
):
    email_address = os.getenv("EMAIL_ADDRESS")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not email_address or not gmail_app_password:
        raise ValueError("Gmail SMTP credentials are missing from .env")

    message = EmailMessage()
    message["Subject"] = f"NIVORA - Order Confirmation #{order_number}"
    message["From"] = f"NIVORA <{email_address}>"
    message["To"] = to_email

    message.set_content(
        f"""
Hello {user_name},

Thank you for shopping with NIVORA!

Your order has been successfully placed.

Order Number: {order_number}
Total Amount: Rs. {total_amount:.2f}

We will notify you when your order is shipped.

Thank you for choosing NIVORA.

Regards,
Team NIVORA
"""
    )

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(email_address, gmail_app_password)
        server.send_message(message)

    return {
        "status": "sent",
        "to_email": to_email,
        "order_number": order_number,
    }




@celery_app.task(
    bind=True,
    name="ecommerce_02.backend.tasks.email_tasks.send_welcome_email_task",
    autoretry_for=(SMTPException, OSError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_welcome_email_task(self, to_email: str, user_name: str):

    email_address = os.getenv("EMAIL_ADDRESS")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not email_address or not gmail_app_password:
        raise ValueError("Gmail SMTP credentials are missing from .env")

    message = EmailMessage()
    message["Subject"] = "Welcome to NIVORA - Your Style Journey Begins!"
    message["From"] = f"NIVORA <{email_address}>"
    message["To"] = to_email

    message.set_content(
        f"""
Hello {user_name},

Welcome to NIVORA!

We are excited to have you as part of our fashion community.

Your account has been successfully created.

Explore our latest collections and discover styles
that match your personality.

Start shopping:
http://localhost:5173/shop

Thank you for choosing NIVORA.

Regards,
Team NIVORA
"""
    )

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(email_address, gmail_app_password)
        server.send_message(message)

    return {
        "status": "sent",
        "to_email": to_email
    }
