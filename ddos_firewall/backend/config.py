"""Configuration settings for the DDoS Firewall application."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database settings
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "ddos_firewall"
    
    # DDoS Protection settings
    MAX_REQUESTS_PER_MINUTE: int = 60
    MAX_REQUESTS_PER_HOUR: int = 1000
    BLOCK_DURATION_MINUTES: int = 15
    WINDOW_SIZE_SECONDS: int = 60
    
    # Monitoring settings
    CLEANUP_INTERVAL_MINUTES: int = 5
    MAX_LOG_AGE_HOURS: int = 24
    
    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()



