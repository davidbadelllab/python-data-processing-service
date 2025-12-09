"""
FastAPI Main Application

Punto de entrada de la API REST del microservicio.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.infrastructure.api.routers import jobs
from src.infrastructure.api.dependencies import get_settings
from src.shared.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Gestiona el ciclo de vida de la aplicación.
    
    Inicializa recursos al arrancar y los limpia al apagar.
    """
    # Startup
    logger.info("Iniciando aplicación...")
    settings = get_settings()
    logger.info(f"Entorno: {settings.environment}")
    
    yield
    
    # Shutdown
    logger.info("Cerrando aplicación...")


def create_app() -> FastAPI:
    """
    Factory function para crear la aplicación FastAPI.
    
    Returns:
        Instancia configurada de FastAPI
    """
    settings = get_settings()
    
    app = FastAPI(
        title="Data Processing Service",
        description="Microservicio de procesamiento de datos con Clean Architecture",
        version="1.0.0",
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
        lifespan=lifespan,
    )
    
    # Configurar CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Registrar routers
    app.include_router(jobs.router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/health", tags=["Health"])
    async def health_check():
        """Endpoint de health check."""
        return {
            "status": "healthy",
            "service": "data-processing-service",
            "version": "1.0.0"
        }
    
    # Root endpoint
    @app.get("/", tags=["Root"])
    async def root():
        """Endpoint raíz."""
        return {
            "message": "Data Processing Service API",
            "docs": "/docs",
            "health": "/health"
        }
    
    return app


# Crear instancia de la aplicación
app = create_app()
