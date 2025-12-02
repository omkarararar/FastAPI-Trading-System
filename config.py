from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """App settings from environment variables"""
    database_url: str
    app_name: str = "FastAPI Trading System"
    debug: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Returns cached settings instance"""
    return Settings()
