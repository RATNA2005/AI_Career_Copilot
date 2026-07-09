import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
    HF_TOKEN = os.getenv("HF_TOKEN", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    
    # DB URL default is SQLite
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./career_copilot.db")
    
    # JWT Auth Config
    JWT_SECRET = os.getenv("JWT_SECRET", "supersecretjwtkeyplaceholderchangeinproduction")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    try:
        JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    except ValueError:
        JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 1440

settings = Config()
