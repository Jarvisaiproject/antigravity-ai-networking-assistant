import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "ANTIGRAVITY AI Networking Assistant"
    ENV: str = "development"
    SECRET_KEY: str = "antigravity_super_secret_production_key_2026"
    PORT: int = 8000
    HOST: str = "127.0.0.1"
    DATABASE_URL: str = "sqlite:///./antigravity.db"
    
    # Official LinkedIn Developer Credentials
    LINKEDIN_CLIENT_ID: str = ""
    LINKEDIN_CLIENT_SECRET: str = ""
    LINKEDIN_REDIRECT_URI: str = "http://127.0.0.1:8000/api/auth/linkedin/callback"

    # AI Settings
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    DEFAULT_AI_MODEL: str = "antigravity-flash-3.6"
    
    # Session & Usage Limits
    MAX_AI_REQUESTS_PER_SESSION: int = 500
    MAX_CANDIDATES_PER_SESSION: int = 100
    MAX_SESSION_DURATION_MINUTES: int = 60
    ESTIMATED_AI_BUDGET_USD: float = 5.00

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
