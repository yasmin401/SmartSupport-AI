import os
from pathlib import Path

from dotenv import load_dotenv


# Project Root
BASE_DIR = Path(__file__).resolve().parent

# Load Environment Variables
load_dotenv(BASE_DIR / ".env")


# =========================
# LLM Provider
# =========================

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER", "groq"
).strip().lower()


# Groq Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# Gemini Configuration (Backup)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-helium"
)


# =========================
# Database
# =========================

DATABASE_URL = os.getenv("DATABASE_URL")


# =========================
# Validation
# =========================

if LLM_PROVIDER == "groq" and not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing!")

elif LLM_PROVIDER == "google" and not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing!")

elif LLM_PROVIDER not in ["groq", "google"]:
    raise ValueError(
        f"Unsupported LLM provider: {LLM_PROVIDER}"
    )