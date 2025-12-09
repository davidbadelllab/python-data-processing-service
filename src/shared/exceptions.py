"""
Shared Exceptions

Excepciones compartidas de la aplicación.
"""

from typing import Any, Dict, Optional


class ApplicationException(Exception):
    """
    Excepción base para errores de la aplicación.
    
    Proporciona estructura común para todas las excepciones
    de la capa de aplicación e infraestructura.
    """
    
    def __init__(
        self,
        message: str,
        code: str = "APPLICATION_ERROR",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        """
        Args:
            message: Mensaje descriptivo del error
            code: Código único del error
            status_code: Código HTTP asociado
            details: Detalles adicionales del error
        """
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte la excepción a diccionario."""
        return {
            "error": self.code,
            "message": self.message,
            "status_code": self.status_code,
            "details": self.details,
        }


class ConfigurationException(ApplicationException):
    """Excepción para errores de configuración."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="CONFIGURATION_ERROR",
            status_code=500,
            details=details,
        )


class ExternalServiceException(ApplicationException):
    """Excepción para errores en servicios externos."""
    
    def __init__(
        self,
        message: str,
        service_name: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="EXTERNAL_SERVICE_ERROR",
            status_code=503,
            details={"service": service_name, **(details or {})},
        )
        self.service_name = service_name


class AuthenticationException(ApplicationException):
    """Excepción para errores de autenticación."""
    
    def __init__(self, message: str = "No autenticado"):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=401,
        )


class AuthorizationException(ApplicationException):
    """Excepción para errores de autorización."""
    
    def __init__(self, message: str = "No autorizado"):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
        )


class RateLimitException(ApplicationException):
    """Excepción para límite de tasa excedido."""
    
    def __init__(
        self,
        message: str = "Límite de solicitudes excedido",
        retry_after: Optional[int] = None,
    ):
        super().__init__(
            message=message,
            code="RATE_LIMIT_ERROR",
            status_code=429,
            details={"retry_after": retry_after} if retry_after else {},
        )
        self.retry_after = retry_after
