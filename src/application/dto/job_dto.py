"""
Job DTOs

Data Transfer Objects para trabajos de procesamiento.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class CreateJobDTO:
    """DTO para crear un nuevo trabajo de procesamiento."""
    
    records: List[Dict[str, Any]]
    source: str
    processing_type: str = "transformation"
    metadata: Optional[Dict[str, Any]] = None
    
    def __post_init__(self) -> None:
        """Validaciones."""
        if not self.records:
            raise ValueError("Se requiere al menos un registro para procesar")
        if not self.source:
            raise ValueError("El origen de datos es requerido")


@dataclass
class JobDTO:
    """DTO para representar un trabajo de procesamiento."""
    
    job_id: str
    status: str
    progress: int
    record_count: int
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error_message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_entity(cls, job: Any) -> "JobDTO":
        """
        Crea un DTO desde una entidad ProcessingJob.
        
        Args:
            job: Entidad ProcessingJob del dominio
            
        Returns:
            DTO con los datos del trabajo
        """
        return cls(
            job_id=str(job.job_id),
            status=job.status.value,
            progress=job.progress,
            record_count=job.record_count,
            created_at=job.created_at.isoformat(),
            started_at=job.started_at.isoformat() if job.started_at else None,
            completed_at=job.completed_at.isoformat() if job.completed_at else None,
            error_message=job.error_message,
            result=job.result,
            metadata=job.metadata,
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el DTO a diccionario."""
        return {
            "job_id": self.job_id,
            "status": self.status,
            "progress": self.progress,
            "record_count": self.record_count,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "error_message": self.error_message,
            "result": self.result,
            "metadata": self.metadata,
        }


@dataclass
class JobListDTO:
    """DTO para lista paginada de trabajos."""
    
    jobs: List[JobDTO]
    total: int
    limit: int
    offset: int
    
    @property
    def has_more(self) -> bool:
        """Indica si hay más resultados disponibles."""
        return (self.offset + len(self.jobs)) < self.total
    
    @property
    def page(self) -> int:
        """Número de página actual (1-indexed)."""
        if self.limit == 0:
            return 1
        return (self.offset // self.limit) + 1
    
    @property
    def total_pages(self) -> int:
        """Número total de páginas."""
        if self.limit == 0:
            return 1
        return (self.total + self.limit - 1) // self.limit
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el DTO a diccionario."""
        return {
            "jobs": [job.to_dict() for job in self.jobs],
            "pagination": {
                "total": self.total,
                "limit": self.limit,
                "offset": self.offset,
                "page": self.page,
                "total_pages": self.total_pages,
                "has_more": self.has_more,
            }
        }
