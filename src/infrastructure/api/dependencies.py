"""
API Dependencies

Dependencias e inyección de dependencias para la API.
"""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from src.infrastructure.config.settings import Settings
from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.ports.output.notification_port import NotificationPort
from src.infrastructure.persistence.repositories.job_repository import InMemoryJobRepository
from src.infrastructure.cache.redis_cache import InMemoryCache
from src.infrastructure.messaging.celery_adapter import LogNotificationAdapter
from src.domain.services.data_processor import DataProcessorService
from src.application.use_cases.process_data import ProcessDataUseCase
from src.application.use_cases.get_job_status import GetJobStatusUseCase
from src.application.use_cases.cancel_job import CancelJobUseCase


@lru_cache
def get_settings() -> Settings:
    """Obtiene la configuración de la aplicación (singleton)."""
    return Settings()


# Instancias singleton para los adaptadores
_job_repository: JobRepositoryPort | None = None
_cache: CachePort | None = None
_notification: NotificationPort | None = None


def get_job_repository() -> JobRepositoryPort:
    """Obtiene el repositorio de trabajos."""
    global _job_repository
    if _job_repository is None:
        _job_repository = InMemoryJobRepository()
    return _job_repository


def get_cache() -> CachePort:
    """Obtiene el adaptador de caché."""
    global _cache
    if _cache is None:
        _cache = InMemoryCache()
    return _cache


def get_notification() -> NotificationPort:
    """Obtiene el adaptador de notificaciones."""
    global _notification
    if _notification is None:
        _notification = LogNotificationAdapter()
    return _notification


def get_processor_service() -> DataProcessorService:
    """Obtiene el servicio de procesamiento."""
    return DataProcessorService()


def get_process_data_use_case(
    job_repository: Annotated[JobRepositoryPort, Depends(get_job_repository)],
    cache: Annotated[CachePort, Depends(get_cache)],
    notification: Annotated[NotificationPort, Depends(get_notification)],
    processor_service: Annotated[DataProcessorService, Depends(get_processor_service)],
) -> ProcessDataUseCase:
    """Obtiene el caso de uso de procesamiento de datos."""
    return ProcessDataUseCase(
        job_repository=job_repository,
        cache=cache,
        notification=notification,
        processor_service=processor_service,
    )


def get_job_status_use_case(
    job_repository: Annotated[JobRepositoryPort, Depends(get_job_repository)],
    cache: Annotated[CachePort, Depends(get_cache)],
) -> GetJobStatusUseCase:
    """Obtiene el caso de uso de consulta de estado."""
    return GetJobStatusUseCase(
        job_repository=job_repository,
        cache=cache,
    )


def get_cancel_job_use_case(
    job_repository: Annotated[JobRepositoryPort, Depends(get_job_repository)],
    cache: Annotated[CachePort, Depends(get_cache)],
    notification: Annotated[NotificationPort, Depends(get_notification)],
) -> CancelJobUseCase:
    """Obtiene el caso de uso de cancelación."""
    return CancelJobUseCase(
        job_repository=job_repository,
        cache=cache,
        notification=notification,
    )
