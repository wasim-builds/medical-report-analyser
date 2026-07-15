import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mediscan.db")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
REPORT_EXPIRY_HOURS = int(os.getenv("REPORT_EXPIRY_HOURS", "24"))
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt"}
MODEL_NAME = "gemini-2.0-flash"
MAX_RETRIES = 3
