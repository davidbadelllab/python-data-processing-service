"""
Cancel Job Use Case

Caso de uso para cancelar un trabajo de procesamiento.
"""

from dataclasses import dataclass
from typing import Optional

from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus
from src.domain.exceptions.domain_exceptions import (
    EntityNotFoundException,
    InvalidJobStateException,
)
from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.ports.output.notification_port import NotificationPort


@dataclass
class CancelJobRequest:
    """Request para cancelar un trabajo."""
    
    job_id: str
    reason: Optional[str] = None


@dataclass
class CancelJobResponse:
    """Response de cancelación de trabajo."""
    
    job_id: str
    status: str
    message: str
    was_processing: bool


class CancelJobUseCase:
    """
    Caso de uso para cancelar un trabajo de procesamiento.
    
    Permite cancelar trabajos que estén pendientes o en procesamiento.
    """
    
    def __init__(
        self,
        job_repository: JobRepositoryPort,
        cache: CachePort,
        notification: NotificationPort,
    ):
        """
        Args:
            job_repository: Puerto de repositorio de trabajos
            cache: Puerto de caché
            notification: Puerto de notificaciones
        """
        self._job_repository = job_repository
        self._cache = cache
        self._notification = notification
    
    async def execute(self, request: CancelJobRequest) -> CancelJobResponse:
        """
        Ejecuta la cancelación del trabajo.
        
        Args:
            request: Solicitud de cancelación
            
        Returns:
            Resultado de la cancelación
            
        Raises:
            EntityNotFoundException: Si el trabajo no existe
            InvalidJobStateException: Si el trabajo no puede ser cancelado
        """
        job_id = JobId.from_string(request.job_id)
        
        # Obtener el trabajo
        job = await self._job_repository.get_by_id(job_id)
        
        if job is None:
            raise EntityNotFoundException(
                entity_type="ProcessingJob",
                entity_id=request.job_id
            )
        
        # Verificar si se puede cancelar
        was_processing = job.status == JobStatus.PROCESSING
        
        if job.is_finished:
            raise InvalidJobStateException(
                current_state=job.status.value,
                target_state=JobStatus.CANCELLED.value,
                job_id=request.job_id
            )
        
        # Cancelar el trabajo
        try:
            job.cancel()
        except ValueError as e:
            raise InvalidJobStateException(
                current_state=job.status.value,
                target_state=JobStatus.CANCELLED.value,
                job_id=request.job_id
            ) from e
        
        # Persistir cambios
        await self._job_repository.save(job)
        
        # Actualizar caché
        await self._cache.set(
            key=f"job:{job_id}:status",
            value=job.status.value,
            ttl=3600
        )
        
        # Notificar cancelación
        await self._notification.notify(
            event_type="job_cancelled",
            payload={
                "job_id": str(job.job_id),
                "reason": request.reason or "Cancelado por el usuario",
                "was_processing": was_processing
            }
        )
        
        return CancelJobResponse(
            job_id=str(job.job_id),
            status=job.status.value,
            message=f"Trabajo cancelado exitosamente" + (
                f": {request.reason}" if request.reason else ""
            ),
            was_processing=was_processing
        )
