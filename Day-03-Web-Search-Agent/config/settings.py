import os
from pathlib import Path
from dotenv import load_dotenv

# Locate project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

class Settings:

    APP_NAME = os.getenv("APP_NAME", "Web Search Agent")
    APP_ENV = os.getenv("APP_ENV", "development")

    # Search configuration
    SEARCH_PROVIDER = os.getenv("SEARCH_PROVIDER", "tavily")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

    # LLM configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "hybrid")

    # Ollama configuration
    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL",
        "qwen2.5:0.5b"
    )

    OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))
    OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
    
    # Gemini configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    # Application limits
    MAX_SEARCH_RESULTS = int(
        os.getenv("MAX_SEARCH_RESULTS", "5")
    )

    REQUEST_TIMEOUT = int(
        os.getenv("REQUEST_TIMEOUT", "20")
    )

settings = Settings()