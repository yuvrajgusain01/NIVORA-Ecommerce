
import os
from pathlib import Path

from celery import Celery
from dotenv import load_dotenv

# Load ecommerce_02/.env
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

REDIS_URL = os.getenv(
    "CELERY_BROKER_URL",
    "redis://localhost:6379/0"
)

RESULT_BACKEND = os.getenv(
    "CELERY_RESULT_BACKEND",
    "redis://localhost:6379/1"
)

celery_app = Celery(
    "nivora",
    broker=REDIS_URL,
    backend=RESULT_BACKEND,
    include=[
        "ecommerce_02.backend.tasks.email_tasks"
    ]
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
)
