"""
Data Processor Input Port

Puerto de entrada para operaciones de procesamiento de datos.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class DataProcessorInputPort(ABC):
    """
    Puerto de entrada para el procesador de datos.
    
    Define las operaciones que el mundo exterior puede solicitar
    al sistema de procesamiento de datos.
    """
    
    @abstractmethod
    async def process_data(
        self,
        records: List[Dict[str, Any]],
        source: str,
        processing_type: str = "transformation",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Inicia el procesamiento de datos.
        
        Args:
            records: Lista de registros a procesar
            source: Origen de los datos
            processing_type: Tipo de procesamiento a aplicar
            metadata: Metadatos adicionales
            
        Returns:
            Información del trabajo creado
        """
        pass
    
    @abstractmethod
    async def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Obtiene el estado de un trabajo.
        
        Args:
            job_id: Identificador del trabajo
            
        Returns:
            Estado actual del trabajo
        """
        pass
    
    @abstractmethod
    async def cancel_job(self, job_id: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancela un trabajo de procesamiento.
        
        Args:
            job_id: Identificador del trabajo a cancelar
            reason: Razón de la cancelación (opcional)
            
        Returns:
            Resultado de la operación de cancelación
        """
        pass
    
    @abstractmethod
    async def list_jobs(
        self,
        status: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """
        Lista trabajos de procesamiento.
        
        Args:
            status: Filtrar por estado (opcional)
            limit: Número máximo de resultados
            offset: Desplazamiento para paginación
            
        Returns:
            Lista de trabajos y metadatos de paginación
        """
        pass
