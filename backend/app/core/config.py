"""
Central application configuration.
All environment-dependent values are loaded here — never hardcode secrets elsewhere.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CareerPilot AI"
    ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Database
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "careerpilot"

    # CORS
    ALLOWED_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # External LLM API (used for interview question generation)
    # Groq free tier is recommended: fast + generous free quota.
    LLM_PROVIDER: str = "groq"  # groq | gemini
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "llama-3.1-8b-instant"

    ENABLE_SEMANTIC_MODEL: bool = False
    ENABLE_SPACY: bool = False

    # File uploads
    MAX_UPLOAD_SIZE_MB: int = 5
    ALLOWED_RESUME_EXTENSIONS: list[str] = [".pdf", ".docx"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
