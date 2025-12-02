from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os


class Settings(BaseSettings):
    """App settings from environment variables"""
    database_url: str
    app_name: str = "FastAPI Trading System"
    debug: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env.local" if os.path.exists(".env.local") else ".env",
        case_sensitive=False,
        extra='ignore'
    )


@lru_cache()
def get_settings() -> Settings:
    """Returns cached settings instance"""
    return Settings()
