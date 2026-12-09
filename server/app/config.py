import os
from pathlib import Path

APP_TOKEN = os.getenv("APP_TOKEN", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
COMPAT_BASE_URL = os.getenv("OPENAI_COMPAT_BASE_URL", "")
COMPAT_API_KEY = os.getenv("OPENAI_COMPAT_API_KEY", "")
COMPAT_MODEL = os.getenv("OPENAI_COMPAT_MODEL", "")
EXPORT_DIR = Path(os.getenv("EXPORT_DIR", "./data/exports")).resolve()
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "30"))
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
