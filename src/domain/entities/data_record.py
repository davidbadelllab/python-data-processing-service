"""
DataRecord Entity

Representa un registro de datos individual que será procesado.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID, uuid4


@dataclass
class DataRecord:
    """
    Entidad que representa un registro de datos a procesar.
    
    Esta es una entidad del dominio con identidad única que encapsula
    los datos de entrada y sus metadatos asociados.
    
    Attributes:
        id: Identificador único del registro
        content: Contenido del registro (puede ser cualquier estructura)
        source: Origen del registro de datos
        created_at: Fecha y hora de creación
        metadata: Información adicional sobre el registro
    """
    
    content: Dict[str, Any]
    source: str
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = field(default_factory=dict)
    
    def __post_init__(self) -> None:
        """Validaciones post-inicialización."""
        if not self.content:
            raise ValueError("El contenido del registro no puede estar vacío")
        if not self.source:
            raise ValueError("El origen del registro es requerido")
    
    def update_metadata(self, key: str, value: Any) -> None:
        """
        Actualiza o agrega un valor en los metadatos.
        
        Args:
            key: Clave del metadato
            value: Valor a asignar
        """
        if self.metadata is None:
            self.metadata = {}
        self.metadata[key] = value
    
    def get_content_keys(self) -> list[str]:
        """
        Obtiene las claves del contenido.
        
        Returns:
            Lista de claves del contenido
        """
        return list(self.content.keys())
    
    def has_field(self, field_name: str) -> bool:
        """
        Verifica si el contenido tiene un campo específico.
        
        Args:
            field_name: Nombre del campo a verificar
            
        Returns:
            True si el campo existe, False en caso contrario
        """
        return field_name in self.content
    
    def __eq__(self, other: object) -> bool:
        """Dos registros son iguales si tienen el mismo ID."""
        if not isinstance(other, DataRecord):
            return False
        return self.id == other.id
    
    def __hash__(self) -> int:
        """Hash basado en el ID."""
        return hash(self.id)
