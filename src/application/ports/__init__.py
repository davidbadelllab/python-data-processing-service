"""
Application Ports

Interfaces (puertos) que definen los contratos entre la aplicación y el mundo exterior.
"""

from src.application.ports.input.data_processor_port import DataProcessorInputPort
from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.ports.output.notification_port import NotificationPort

__all__ = [
    "DataProcessorInputPort",
    "JobRepositoryPort",
    "CachePort",
    "NotificationPort",
]
