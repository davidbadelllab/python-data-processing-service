"""
Job Repository Port

Puerto de salida para persistencia de trabajos de procesamiento.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.entities.processing_job import ProcessingJob
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus


class JobRepositoryPort(ABC):
    """
    Puerto de repositorio para trabajos de procesamiento.
    
    Define las operaciones de persistencia necesarias para
    los trabajos de procesamiento de datos.
    """
    
    @abstractmethod
    async def save(self, job: ProcessingJob) -> None:
        """
        Guarda o actualiza un trabajo.
        
        Args:
            job: Trabajo a persistir
        """
        pass
    
    @abstractmethod
    async def get_by_id(self, job_id: JobId) -> Optional[ProcessingJob]:
        """
        Obtiene un trabajo por su identificador.
        
        Args:
            job_id: Identificador del trabajo
            
        Returns:
            El trabajo si existe, None en caso contrario
        """
        pass
    
    @abstractmethod
    async def find_by_status(
        self,
        status: JobStatus,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """
        Busca trabajos por estado.
        
        Args:
            status: Estado a buscar
            limit: Número máximo de resultados
            offset: Desplazamiento para paginación
            
        Returns:
            Lista de trabajos con el estado especificado
        """
        pass
    
    @abstractmethod
    async def find_all(
        self,
        limit: int = 10,
        offset: int = 0,
    ) -> List[ProcessingJob]:
        """
        Obtiene todos los trabajos paginados.
        
        Args:
            limit: Número máximo de resultados
            offset: Desplazamiento para paginación
            
        Returns:
            Lista de trabajos
        """
        pass
    
    @abstractmethod
    async def delete(self, job_id: JobId) -> bool:
        """
        Elimina un trabajo.
        
        Args:
            job_id: Identificador del trabajo a eliminar
            
        Returns:
            True si se eliminó, False si no existía
        """
        pass
    
    @abstractmethod
    async def count(self, status: Optional[JobStatus] = None) -> int:
        """
        Cuenta trabajos, opcionalmente filtrados por estado.
        
        Args:
            status: Estado a filtrar (opcional)
            
        Returns:
            Número de trabajos
        """
        pass
