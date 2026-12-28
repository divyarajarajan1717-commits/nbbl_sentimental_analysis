"""Backend settings, read from backend/.env."""

import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
MASK_PII = os.getenv("MASK_PII", "true").strip().lower() != "false"
DATABASE_PATH = PROJECT_DIR / os.getenv("DATABASE_PATH", "data/feedback.db").strip()
