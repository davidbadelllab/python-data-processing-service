"""
API Routers

Routers de la API REST.
"""

from src.infrastructure.api.routers.jobs import router as jobs_router

__all__ = ["jobs_router"]
