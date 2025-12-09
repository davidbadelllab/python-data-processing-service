"""
API Module

Módulo que contiene la API REST implementada con FastAPI.
"""

from src.infrastructure.api.main import app, create_app

__all__ = ["app", "create_app"]
