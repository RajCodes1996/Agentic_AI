
import os
from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


# ==========================================
# APPLICATION SETTINGS
# ==========================================

APP_NAME = "AI Data Analyst Agent"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"


# ==========================================
# LLM CONFIGURATION
# ==========================================

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")


# ==========================================
# DATASET CONFIGURATION
# ==========================================

MAX_UPLOAD_SIZE_MB = int(
    os.getenv("MAX_UPLOAD_SIZE_MB", "50")
)

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


# ==========================================
# REPORT CONFIGURATION
# ==========================================

REPORTS_DIR = PROJECT_ROOT / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# CONFIGURATION VALIDATION
# ==========================================

SUPPORTED_LLM_PROVIDERS = {"ollama", "gemini", "hybrid"}

if LLM_PROVIDER not in SUPPORTED_LLM_PROVIDERS:
    raise ValueError(
        f"Unsupported LLM provider: {LLM_PROVIDER}"
    )
