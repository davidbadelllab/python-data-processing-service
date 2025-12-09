"""
Pytest Configuration

Configuración global de pytest para todos los tests.
"""

import asyncio
from typing import Generator

import pytest


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """
    Crea un event loop para toda la sesión de tests.
    
    Esto evita problemas con tests async que necesitan
    el mismo event loop.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
def reset_singletons():
    """
    Reset de singletons entre tests.
    
    Asegura que cada test tenga un estado limpio.
    """
    # Limpiar dependencias singleton
    from src.infrastructure.api import dependencies
    dependencies._job_repository = None
    dependencies._cache = None
    dependencies._notification = None
    
    yield
    
    # Limpiar después del test
    dependencies._job_repository = None
    dependencies._cache = None
    dependencies._notification = None
