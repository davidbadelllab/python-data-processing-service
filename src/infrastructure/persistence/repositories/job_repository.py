"""
Job Repository Implementation

Implementaciones del puerto de repositorio de trabajos.
"""

from typing import Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.domain.entities.processing_job import ProcessingJob
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus
from src.infrastructure.persistence.models.job_model import JobModel


class SQLAlchemyJobRepository(JobRepositoryPort):
    """
    Implementación del repositorio usando SQLAlchemy.
    
    Adaptador que implementa el puerto de repositorio usando
    SQLAlchemy para persistencia en base de datos relacional.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Args:
            session: Sesión de SQLAlchemy
        """
        self._session = session
    
    async def save(self, job: ProcessingJob) -> None:
        """Guarda o actualiza un trabajo."""
        model = JobModel.from_entity(job)
        await self._session.merge(model)
        await self._session.flush()
    
    async def get_by_id(self, job_id: JobId) -> Optional[ProcessingJob]:
        """Obtiene un trabajo por ID."""
        result = await self._session.execute(
            select(JobModel).where(JobModel.id == str(job_id))
        )
        model = result.scalar_one_or_none()
        
        if model is None:
            return None
        
        return model.to_entity()
    
    async def find_by_status(
        self,
        status: JobStatus,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """Busca trabajos por estado."""
        result = await self._session.execute(
            select(JobModel)
            .where(JobModel.status == status.value)
            .order_by(JobModel.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        models = result.scalars().all()
        
        return [model.to_entity() for model in models]
    
    async def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """Obtiene todos los trabajos paginados."""
        result = await self._session.execute(
            select(JobModel)
            .order_by(JobModel.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        models = result.scalars().all()
        
        return [model.to_entity() for model in models]
    
    async def delete(self, job_id: JobId) -> bool:
        """Elimina un trabajo."""
        result = await self._session.execute(
            select(JobModel).where(JobModel.id == str(job_id))
        )
        model = result.scalar_one_or_none()
        
        if model is None:
            return False
        
        await self._session.delete(model)
        await self._session.flush()
        return True
    
    async def count(self, status: Optional[JobStatus] = None) -> int:
        """Cuenta trabajos."""
        query = select(func.count(JobModel.id))
        
        if status is not None:
            query = query.where(JobModel.status == status.value)
        
        result = await self._session.execute(query)
        return result.scalar() or 0


class InMemoryJobRepository(JobRepositoryPort):
    """
    Implementación en memoria del repositorio.
    
    Útil para testing y desarrollo sin base de datos.
    """
    
    def __init__(self):
        """Inicializa el almacenamiento en memoria."""
        self._storage: Dict[str, ProcessingJob] = {}
    
    async def save(self, job: ProcessingJob) -> None:
        """Guarda un trabajo en memoria."""
        self._storage[str(job.job_id)] = job
    
    async def get_by_id(self, job_id: JobId) -> Optional[ProcessingJob]:
        """Obtiene un trabajo por ID."""
        return self._storage.get(str(job_id))
    
    async def find_by_status(
        self,
        status: JobStatus,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """Busca trabajos por estado."""
        jobs = [
            job for job in self._storage.values()
            if job.status == status
        ]
        # Ordenar por fecha de creación descendente
        jobs.sort(key=lambda j: j.created_at, reverse=True)
        return jobs[offset:offset + limit]
    
    async def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """Obtiene todos los trabajos."""
        jobs = list(self._storage.values())
        jobs.sort(key=lambda j: j.created_at, reverse=True)
        return jobs[offset:offset + limit]
    
    async def delete(self, job_id: JobId) -> bool:
        """Elimina un trabajo."""
        key = str(job_id)
        if key in self._storage:
            del self._storage[key]
            return True
        return False
    
    async def count(self, status: Optional[JobStatus] = None) -> int:
        """Cuenta trabajos."""
        if status is None:
            return len(self._storage)
        
        return sum(1 for job in self._storage.values() if job.status == status)
