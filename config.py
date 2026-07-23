import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
RAG_DOC_DIR = BASE_DIR.parent / "RAG_doc"



class Config:
    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL"
    )
    
    # OpenRouter
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_BASE_URL = "OPENROUTER_BASE_URL"
    DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL")
    
    # File Upload
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50 * 1024 * 1024))  # 50 MB
    ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
    UPLOAD_DIR = str(UPLOAD_DIR)
    RAG_DOC_DIR = str(RAG_DOC_DIR)

config = Config()