from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field
import os

class Settings(BaseSettings):
    APP_NAME: str = "Krishi Mitra"
    APP_ENV: str = "development"
    SECRET_KEY: str = "replace-with-a-secure-random-secret-krishi-mitra-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Groq API Configuration
    GROQ_API_KEY: Optional[str] = Field(default=None, env="GROQ_API_KEY")
    # Recommended default: llama-3.3-70b-versatile for superior multilingual and reasoning support
    GROQ_MODEL: str = Field(default="llama-3.3-70b-versatile", env="GROQ_MODEL")
    GROQ_BASE_URL: str = Field(default="https://api.groq.com/openai/v1", env="GROQ_BASE_URL")
    GROQ_REQUEST_TIMEOUT: float = 30.0

    # URLs
    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8000"

    # Database
    DATABASE_URL: str = "sqlite:///./krishi_mitra.db"

    # Optional integrations
    WEATHER_API_KEY: Optional[str] = None
    MARKET_DATA_API_KEY: Optional[str] = None
    SPEECH_TO_TEXT_API_KEY: Optional[str] = None
    TEXT_TO_SPEECH_API_KEY: Optional[str] = None
    OCR_API_KEY: Optional[str] = None
    MAPS_API_KEY: Optional[str] = None

    # Supported Languages
    SUPPORTED_LANGUAGES: List[str] = ["kn", "en", "hi"]
    DEFAULT_LANGUAGE: str = "kn"  # Prioritize Kannada

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
