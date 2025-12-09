"""
Get Job Status Use Case

Caso de uso para obtener el estado de un trabajo de procesamiento.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional

from src.domain.value_objects.job_id import JobId
from src.domain.exceptions.domain_exceptions import EntityNotFoundException
from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.dto.job_dto import JobDTO


@dataclass
class GetJobStatusRequest:
    """Request para obtener estado de un trabajo."""
    
    job_id: str


@dataclass
class GetJobStatusResponse:
    """Response con el estado del trabajo."""
    
    job_id: str
    status: str
    progress: int
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    error_message: Optional[str]
    result: Optional[Dict[str, Any]]
    duration_seconds: Optional[float]


class GetJobStatusUseCase:
    """
    Caso de uso para consultar el estado de un trabajo.
    
    Utiliza caché para acceso rápido y fallback al repositorio
    si el dato no está en caché.
    """
    
    def __init__(
        self,
        job_repository: JobRepositoryPort,
        cache: CachePort,
    ):
        """
        Args:
            job_repository: Puerto de repositorio de trabajos
            cache: Puerto de caché
        """
        self._job_repository = job_repository
        self._cache = cache
    
    async def execute(self, request: GetJobStatusRequest) -> GetJobStatusResponse:
        """
        Ejecuta la consulta de estado del trabajo.
        
        Args:
            request: Solicitud con el ID del trabajo
            
        Returns:
            Estado actual del trabajo
            
        Raises:
            EntityNotFoundException: Si el trabajo no existe
        """
        job_id = JobId.from_string(request.job_id)
        
        # Intentar obtener del caché primero
        cached_status = await self._cache.get(f"job:{job_id}:status")
        
        # Obtener el trabajo completo del repositorio
        job = await self._job_repository.get_by_id(job_id)
        
        if job is None:
            raise EntityNotFoundException(
                entity_type="ProcessingJob",
                entity_id=request.job_id
            )
        
        # Actualizar caché si es necesario
        if cached_status != job.status.value:
            await self._cache.set(
                key=f"job:{job_id}:status",
                value=job.status.value,
                ttl=3600
            )
        
        return GetJobStatusResponse(
            job_id=str(job.job_id),
            status=job.status.value,
            progress=job.progress,
            created_at=job.created_at.isoformat(),
            started_at=job.started_at.isoformat() if job.started_at else None,
            completed_at=job.completed_at.isoformat() if job.completed_at else None,
            error_message=job.error_message,
            result=job.result,
            duration_seconds=job.duration_seconds
        )
    
    async def execute_quick(self, request: GetJobStatusRequest) -> str:
        """
        Consulta rápida del estado (solo desde caché).
        
        Args:
            request: Solicitud con el ID del trabajo
            
        Returns:
            Estado del trabajo o "unknown" si no está en caché
        """
        cached_status = await self._cache.get(f"job:{request.job_id}:status")
        return cached_status or "unknown"
