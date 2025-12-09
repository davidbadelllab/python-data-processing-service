"""
JobStatus Value Object

Value Object que representa el estado de un trabajo de procesamiento.
"""

from enum import Enum
from typing import Set


class JobStatus(Enum):
    """
    Enumeración que representa los posibles estados de un trabajo.
    
    Estados del ciclo de vida:
    - PENDING: Trabajo creado, esperando ser procesado
    - PROCESSING: Trabajo en ejecución
    - COMPLETED: Trabajo finalizado exitosamente
    - FAILED: Trabajo finalizado con errores
    - CANCELLED: Trabajo cancelado por el usuario
    """
    
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    
    @property
    def is_terminal(self) -> bool:
        """
        Indica si el estado es terminal (no puede cambiar).
        
        Returns:
            True si el estado es terminal
        """
        return self in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED)
    
    @property
    def is_active(self) -> bool:
        """
        Indica si el trabajo está activo (pendiente o en proceso).
        
        Returns:
            True si el trabajo está activo
        """
        return self in (JobStatus.PENDING, JobStatus.PROCESSING)
    
    def can_transition_to(self, new_status: "JobStatus") -> bool:
        """
        Verifica si es válida la transición al nuevo estado.
        
        Args:
            new_status: Estado al que se quiere transicionar
            
        Returns:
            True si la transición es válida
        """
        valid_transitions: dict[JobStatus, Set[JobStatus]] = {
            JobStatus.PENDING: {JobStatus.PROCESSING, JobStatus.CANCELLED},
            JobStatus.PROCESSING: {JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED},
            JobStatus.COMPLETED: set(),  # Estado terminal
            JobStatus.FAILED: set(),      # Estado terminal
            JobStatus.CANCELLED: set(),   # Estado terminal
        }
        return new_status in valid_transitions.get(self, set())
    
    @classmethod
    def from_string(cls, value: str) -> "JobStatus":
        """
        Crea un JobStatus desde una cadena.
        
        Args:
            value: Valor del estado en cadena
            
        Returns:
            JobStatus correspondiente
            
        Raises:
            ValueError: Si el valor no es un estado válido
        """
        try:
            return cls(value.lower())
        except ValueError:
            valid_values = [s.value for s in cls]
            raise ValueError(
                f"Estado inválido: '{value}'. Estados válidos: {valid_values}"
            )
    
    def __str__(self) -> str:
        """Representación en cadena del estado."""
        return self.value
