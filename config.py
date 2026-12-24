import os
from pathlib import Path
from dotenv import load_dotenv

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# API Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# LLM Configuration
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-helium")

# Database
DATABASE_URL = os.getenv("DATABASE_URL")

# Validate API Key
if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY is missing. Please check your .env file."
    )