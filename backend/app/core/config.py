import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration settings."""
    
    # Application
    app_name: str = "Backend REST API"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 12000
    
    # Google OAuth2 Configuration
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:12000/auth/callback"
    
    # Session / Security
    secret_key: str = "your-secret-key-change-in-production"
    
    # Frontend URL for redirects after auth
    frontend_url: str = "http://localhost:12000"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
