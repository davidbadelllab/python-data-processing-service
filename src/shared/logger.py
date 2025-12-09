"""
Logger Module

Configuración de logging estructurado usando structlog.
"""

import logging
import sys
from typing import Any, Optional

import structlog
from structlog.types import Processor


def setup_logging(
    level: str = "INFO",
    format_type: str = "json",
    service_name: str = "data-processing-service",
) -> None:
    """
    Configura el logging de la aplicación.
    
    Args:
        level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_type: Formato de salida ('json' o 'console')
        service_name: Nombre del servicio para incluir en los logs
    """
    # Configurar nivel de logging
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Procesadores comunes
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.TimeStamper(fmt="iso"),
    ]
    
    if format_type == "json":
        # Formato JSON para producción
        processors: list[Processor] = shared_processors + [
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ]
    else:
        # Formato legible para desarrollo
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True),
        ]
    
    # Configurar structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    # Configurar logging estándar también
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )


def get_logger(name: Optional[str] = None) -> structlog.BoundLogger:
    """
    Obtiene un logger configurado.
    
    Args:
        name: Nombre del logger (generalmente __name__)
        
    Returns:
        Logger configurado
    """
    return structlog.get_logger(name or __name__)


class LoggerAdapter:
    """
    Adaptador de logging para compatibilidad con diferentes sistemas.
    """
    
    def __init__(self, name: str):
        """
        Args:
            name: Nombre del logger
        """
        self._logger = get_logger(name)
        self._context: dict[str, Any] = {}
    
    def bind(self, **kwargs: Any) -> "LoggerAdapter":
        """
        Añade contexto al logger.
        
        Args:
            **kwargs: Pares clave-valor para añadir al contexto
            
        Returns:
            Nueva instancia con el contexto añadido
        """
        new_adapter = LoggerAdapter(self._logger.name or "")
        new_adapter._context = {**self._context, **kwargs}
        return new_adapter
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log a nivel DEBUG."""
        self._logger.debug(message, **{**self._context, **kwargs})
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Log a nivel INFO."""
        self._logger.info(message, **{**self._context, **kwargs})
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log a nivel WARNING."""
        self._logger.warning(message, **{**self._context, **kwargs})
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Log a nivel ERROR."""
        self._logger.error(message, **{**self._context, **kwargs})
    
    def critical(self, message: str, **kwargs: Any) -> None:
        """Log a nivel CRITICAL."""
        self._logger.critical(message, **{**self._context, **kwargs})
    
    def exception(self, message: str, **kwargs: Any) -> None:
        """Log de excepción con traceback."""
        self._logger.exception(message, **{**self._context, **kwargs})
