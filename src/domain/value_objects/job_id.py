"""
JobId Value Object

Value Object que representa el identificador único de un trabajo de procesamiento.
"""

from dataclasses import dataclass
from uuid import UUID, uuid4


@dataclass(frozen=True)
class JobId:
    """
    Value Object que encapsula el identificador de un trabajo.
    
    Es inmutable y proporciona validación del formato UUID.
    
    Attributes:
        value: El valor UUID del identificador
    """
    
    value: UUID
    
    def __post_init__(self) -> None:
        """Valida que el valor sea un UUID válido."""
        if not isinstance(self.value, UUID):
            raise ValueError(f"JobId debe ser un UUID, recibido: {type(self.value)}")
    
    @classmethod
    def generate(cls) -> "JobId":
        """
        Genera un nuevo JobId único.
        
        Returns:
            Nueva instancia de JobId con UUID generado
        """
        return cls(value=uuid4())
    
    @classmethod
    def from_string(cls, value: str) -> "JobId":
        """
        Crea un JobId desde una cadena UUID.
        
        Args:
            value: Cadena con formato UUID
            
        Returns:
            Nueva instancia de JobId
            
        Raises:
            ValueError: Si la cadena no es un UUID válido
        """
        try:
            return cls(value=UUID(value))
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Formato de JobId inválido: {value}") from e
    
    def __str__(self) -> str:
        """Representación en cadena del JobId."""
        return str(self.value)
    
    def __repr__(self) -> str:
        """Representación para debugging."""
        return f"JobId({self.value})"
