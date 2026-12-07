import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

# Load ecommerce_02/.env
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")


def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise RuntimeError(
            "SUPABASE_URL or SUPABASE_PUBLISHABLE_KEY is missing from .env"
        )

    # Create a separate client for each operation.
    # This avoids sharing mutable authentication sessions between requests.
    return create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)
