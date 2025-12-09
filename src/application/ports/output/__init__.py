"""
Output Ports

Puertos de salida que definen cómo la aplicación interactúa con el mundo exterior.
"""

from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.ports.output.notification_port import NotificationPort

__all__ = ["JobRepositoryPort", "CachePort", "NotificationPort"]
