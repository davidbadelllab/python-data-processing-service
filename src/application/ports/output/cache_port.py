"""
Cache Port

Puerto de salida para operaciones de caché.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional


class CachePort(ABC):
    """
    Puerto de caché para almacenamiento temporal de datos.
    
    Define las operaciones de caché necesarias para optimizar
    el acceso a datos frecuentemente consultados.
    """
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """
        Obtiene un valor del caché.
        
        Args:
            key: Clave del valor a obtener
            
        Returns:
            El valor si existe, None en caso contrario
        """
        pass
    
    @abstractmethod
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """
        Almacena un valor en el caché.
        
        Args:
            key: Clave bajo la cual almacenar el valor
            value: Valor a almacenar
            ttl: Tiempo de vida en segundos (opcional)
        """
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """
        Elimina un valor del caché.
        
        Args:
            key: Clave del valor a eliminar
            
        Returns:
            True si se eliminó, False si no existía
        """
        pass
    
    @abstractmethod
    async def exists(self, key: str) -> bool:
        """
        Verifica si una clave existe en el caché.
        
        Args:
            key: Clave a verificar
            
        Returns:
            True si existe, False en caso contrario
        """
        pass
    
    @abstractmethod
    async def clear_pattern(self, pattern: str) -> int:
        """
        Elimina todas las claves que coincidan con un patrón.
        
        Args:
            pattern: Patrón de búsqueda (ej: "job:*")
            
        Returns:
            Número de claves eliminadas
        """
        pass
    
    @abstractmethod
    async def increment(self, key: str, amount: int = 1) -> int:
        """
        Incrementa un valor numérico en el caché.
        
        Args:
            key: Clave del contador
            amount: Cantidad a incrementar
            
        Returns:
            Nuevo valor después del incremento
        """
        pass
