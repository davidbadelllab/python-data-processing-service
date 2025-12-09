"""
ProcessingJob Entity

Representa un trabajo de procesamiento de datos con su estado y progreso.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus
from src.domain.entities.data_record import DataRecord


@dataclass
class ProcessingJob:
    """
    Entidad Agregada que representa un trabajo de procesamiento.
    
    Esta es la entidad raíz del agregado de procesamiento. Encapsula
    toda la lógica de negocio relacionada con el ciclo de vida de un
    trabajo de procesamiento de datos.
    
    Attributes:
        job_id: Identificador único del trabajo
        status: Estado actual del trabajo
        records: Lista de registros a procesar
        created_at: Fecha de creación
        started_at: Fecha de inicio del procesamiento
        completed_at: Fecha de finalización
        error_message: Mensaje de error si falló
        progress: Porcentaje de progreso (0-100)
        result: Resultado del procesamiento
    """
    
    job_id: JobId
    records: List[DataRecord] = field(default_factory=list)
    status: JobStatus = field(default=JobStatus.PENDING)
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    progress: int = 0
    result: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def create(cls, records: List[DataRecord], metadata: Optional[Dict[str, Any]] = None) -> "ProcessingJob":
        """
        Factory method para crear un nuevo trabajo de procesamiento.
        
        Args:
            records: Lista de registros a procesar
            metadata: Metadatos opcionales del trabajo
            
        Returns:
            Nueva instancia de ProcessingJob
        """
        return cls(
            job_id=JobId.generate(),
            records=records,
            metadata=metadata or {}
        )
    
    def start(self) -> None:
        """
        Inicia el procesamiento del trabajo.
        
        Raises:
            ValueError: Si el trabajo no puede ser iniciado desde su estado actual
        """
        if not self.status.can_transition_to(JobStatus.PROCESSING):
            raise ValueError(
                f"No se puede iniciar el trabajo desde el estado {self.status.value}"
            )
        self.status = JobStatus.PROCESSING
        self.started_at = datetime.utcnow()
    
    def update_progress(self, progress: int) -> None:
        """
        Actualiza el progreso del trabajo.
        
        Args:
            progress: Porcentaje de progreso (0-100)
            
        Raises:
            ValueError: Si el progreso está fuera de rango o el trabajo no está en procesamiento
        """
        if self.status != JobStatus.PROCESSING:
            raise ValueError("Solo se puede actualizar el progreso de trabajos en procesamiento")
        if not 0 <= progress <= 100:
            raise ValueError("El progreso debe estar entre 0 y 100")
        self.progress = progress
    
    def complete(self, result: Dict[str, Any]) -> None:
        """
        Marca el trabajo como completado exitosamente.
        
        Args:
            result: Resultado del procesamiento
            
        Raises:
            ValueError: Si el trabajo no puede ser completado desde su estado actual
        """
        if not self.status.can_transition_to(JobStatus.COMPLETED):
            raise ValueError(
                f"No se puede completar el trabajo desde el estado {self.status.value}"
            )
        self.status = JobStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.progress = 100
        self.result = result
    
    def fail(self, error_message: str) -> None:
        """
        Marca el trabajo como fallido.
        
        Args:
            error_message: Descripción del error
            
        Raises:
            ValueError: Si el trabajo no puede fallar desde su estado actual
        """
        if not self.status.can_transition_to(JobStatus.FAILED):
            raise ValueError(
                f"No se puede marcar como fallido el trabajo desde el estado {self.status.value}"
            )
        self.status = JobStatus.FAILED
        self.completed_at = datetime.utcnow()
        self.error_message = error_message
    
    def cancel(self) -> None:
        """
        Cancela el trabajo.
        
        Raises:
            ValueError: Si el trabajo no puede ser cancelado desde su estado actual
        """
        if not self.status.can_transition_to(JobStatus.CANCELLED):
            raise ValueError(
                f"No se puede cancelar el trabajo desde el estado {self.status.value}"
            )
        self.status = JobStatus.CANCELLED
        self.completed_at = datetime.utcnow()
    
    @property
    def is_finished(self) -> bool:
        """Verifica si el trabajo ha terminado (exitoso, fallido o cancelado)."""
        return self.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED)
    
    @property
    def duration_seconds(self) -> Optional[float]:
        """Calcula la duración del trabajo en segundos."""
        if self.started_at is None:
            return None
        end_time = self.completed_at or datetime.utcnow()
        return (end_time - self.started_at).total_seconds()
    
    @property
    def record_count(self) -> int:
        """Número de registros en el trabajo."""
        return len(self.records)
    
    def __eq__(self, other: object) -> bool:
        """Dos trabajos son iguales si tienen el mismo ID."""
        if not isinstance(other, ProcessingJob):
            return False
        return self.job_id == other.job_id
    
    def __hash__(self) -> int:
        """Hash basado en el ID del trabajo."""
        return hash(self.job_id)
