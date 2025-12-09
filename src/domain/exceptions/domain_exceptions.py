"""
Domain Exceptions

Excepciones del dominio que representan errores de negocio.
"""

from typing import Any, Optional


class DomainException(Exception):
    """
    Excepción base para todos los errores del dominio.
    
    Todas las excepciones del dominio deben heredar de esta clase
    para permitir un manejo uniforme de errores de negocio.
    """
    
    def __init__(self, message: str, code: Optional[str] = None, details: Optional[dict[str, Any]] = None):
        """
        Args:
            message: Mensaje descriptivo del error
            code: Código único del error para identificación
            details: Detalles adicionales del error
        """
        super().__init__(message)
        self.message = message
        self.code = code or "DOMAIN_ERROR"
        self.details = details or {}
    
    def to_dict(self) -> dict[str, Any]:
        """Convierte la excepción a diccionario para serialización."""
        return {
            "error": self.code,
            "message": self.message,
            "details": self.details
        }


class EntityNotFoundException(DomainException):
    """
    Excepción lanzada cuando una entidad no es encontrada.
    
    Utilizada cuando se busca una entidad por su identificador
    y no existe en el sistema.
    """
    
    def __init__(self, entity_type: str, entity_id: Any):
        """
        Args:
            entity_type: Tipo de entidad buscada
            entity_id: Identificador de la entidad
        """
        message = f"{entity_type} con ID '{entity_id}' no encontrado"
        super().__init__(
            message=message,
            code="ENTITY_NOT_FOUND",
            details={"entity_type": entity_type, "entity_id": str(entity_id)}
        )
        self.entity_type = entity_type
        self.entity_id = entity_id


class InvalidJobStateException(DomainException):
    """
    Excepción lanzada cuando se intenta una transición de estado inválida.
    
    Ocurre cuando se intenta cambiar el estado de un trabajo
    a un estado no permitido desde el estado actual.
    """
    
    def __init__(self, current_state: str, target_state: str, job_id: Optional[str] = None):
        """
        Args:
            current_state: Estado actual del trabajo
            target_state: Estado al que se intentó transicionar
            job_id: Identificador del trabajo (opcional)
        """
        message = f"Transición inválida de '{current_state}' a '{target_state}'"
        if job_id:
            message = f"Job {job_id}: {message}"
        
        super().__init__(
            message=message,
            code="INVALID_JOB_STATE",
            details={
                "current_state": current_state,
                "target_state": target_state,
                "job_id": job_id
            }
        )
        self.current_state = current_state
        self.target_state = target_state
        self.job_id = job_id


class InvalidJobIdException(DomainException):
    """
    Excepción lanzada cuando el formato del JobId es inválido.
    """
    
    def __init__(self, invalid_value: str):
        """
        Args:
            invalid_value: Valor inválido proporcionado
        """
        message = f"Formato de JobId inválido: '{invalid_value}'"
        super().__init__(
            message=message,
            code="INVALID_JOB_ID",
            details={"invalid_value": invalid_value}
        )
        self.invalid_value = invalid_value


class ProcessingException(DomainException):
    """
    Excepción lanzada cuando ocurre un error durante el procesamiento.
    
    Representa errores que ocurren durante la ejecución de la
    lógica de procesamiento de datos.
    """
    
    def __init__(self, message: str, job_id: Optional[str] = None, record_id: Optional[str] = None):
        """
        Args:
            message: Descripción del error de procesamiento
            job_id: Identificador del trabajo afectado
            record_id: Identificador del registro que causó el error
        """
        super().__init__(
            message=message,
            code="PROCESSING_ERROR",
            details={"job_id": job_id, "record_id": record_id}
        )
        self.job_id = job_id
        self.record_id = record_id


class ValidationException(DomainException):
    """
    Excepción lanzada cuando falla la validación de datos.
    
    Utilizada para errores de validación de reglas de negocio.
    """
    
    def __init__(self, message: str, field: Optional[str] = None, value: Any = None):
        """
        Args:
            message: Descripción del error de validación
            field: Campo que falló la validación
            value: Valor que causó el error
        """
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details={"field": field, "value": str(value) if value is not None else None}
        )
        self.field = field
        self.value = value
