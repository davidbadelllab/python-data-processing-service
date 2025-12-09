"""
Application Settings

Configuración centralizada de la aplicación usando Pydantic Settings.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Configuración de la aplicación.
    
    Carga valores desde variables de entorno y archivo .env.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Application
    app_name: str = "Data Processing Service"
    environment: str = "development"
    debug: bool = True
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    allowed_origins: List[str] = ["*"]
    
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/dataprocessing"
    database_pool_size: int = 5
    database_max_overflow: int = 10
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = 3600
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Processing
    max_batch_size: int = 1000
    processing_timeout: int = 300
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    @property
    def is_production(self) -> bool:
        """Indica si está en producción."""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Indica si está en desarrollo."""
        return self.environment.lower() == "development"
    
    @property
    def is_testing(self) -> bool:
        """Indica si está en modo testing."""
        return self.environment.lower() == "testing"


@lru_cache
def get_settings() -> Settings:
    """
    Obtiene la instancia de configuración (singleton).
    
    Returns:
        Instancia de Settings
    """
    return Settings()
