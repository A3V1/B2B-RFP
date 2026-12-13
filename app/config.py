# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./rfp.sqlite3"
    UPLOAD_DIR: str = "./uploads"
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "openrouter/fusion"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
