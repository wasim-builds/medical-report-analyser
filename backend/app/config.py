import os
from dotenv import load_dotenv

load_dotenv()

# ── Ollama (local model — no API limits) ─────────────────────────────────────
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")   # fast + free + local

# ── App Settings ─────────────────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mediscan.db")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
REPORT_EXPIRY_HOURS = int(os.getenv("REPORT_EXPIRY_HOURS", "24"))
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt"}
MAX_RETRIES = 3
