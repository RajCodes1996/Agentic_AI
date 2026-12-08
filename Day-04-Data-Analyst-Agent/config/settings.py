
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

# Primary provider
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()

# Fallback provider
LLM_FALLBACK_PROVIDER = os.getenv(
    "LLM_FALLBACK_PROVIDER", "ollama"
).lower()

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL", "openai/gpt-oss-120b"
)

# Ollama
OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL", "qwen2.5:0.5b"
)

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL", "http://localhost:11434"
)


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

SUPPORTED_LLM_PROVIDERS = {"groq", "ollama"}

if LLM_PROVIDER not in SUPPORTED_LLM_PROVIDERS:
    raise ValueError(
        f"Unsupported primary LLM provider: {LLM_PROVIDER}"
    )

if LLM_FALLBACK_PROVIDER not in SUPPORTED_LLM_PROVIDERS:
    raise ValueError(
        f"Unsupported fallback LLM provider: "
        f"{LLM_FALLBACK_PROVIDER}"
    )

if LLM_PROVIDER == LLM_FALLBACK_PROVIDER:
    raise ValueError(
        "Primary and fallback LLM providers must be different."
    )
