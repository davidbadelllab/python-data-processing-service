"""
Redis Cache Implementation

Implementaciones del puerto de caché.
"""

import json
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from src.application.ports.output.cache_port import CachePort


class RedisCache(CachePort):
    """
    Implementación del caché usando Redis.
    
    Adaptador que implementa el puerto de caché usando Redis
    para almacenamiento distribuido de alta velocidad.
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        """
        Args:
            redis_url: URL de conexión a Redis
        """
        self._redis_url = redis_url
        self._client: Any = None
    
    async def _get_client(self) -> Any:
        """Obtiene o crea el cliente Redis."""
        if self._client is None:
            import redis.asyncio as redis
            self._client = redis.from_url(
                self._redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
        return self._client
    
    async def get(self, key: str) -> Optional[Any]:
        """Obtiene un valor del caché."""
        client = await self._get_client()
        value = await client.get(key)
        
        if value is None:
            return None
        
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """Almacena un valor en el caché."""
        client = await self._get_client()
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        if ttl:
            await client.setex(key, ttl, value)
        else:
            await client.set(key, value)
    
    async def delete(self, key: str) -> bool:
        """Elimina un valor del caché."""
        client = await self._get_client()
        result = await client.delete(key)
        return result > 0
    
    async def exists(self, key: str) -> bool:
        """Verifica si una clave existe."""
        client = await self._get_client()
        return await client.exists(key) > 0
    
    async def clear_pattern(self, pattern: str) -> int:
        """Elimina claves que coincidan con un patrón."""
        client = await self._get_client()
        keys = await client.keys(pattern)
        
        if not keys:
            return 0
        
        return await client.delete(*keys)
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Incrementa un contador."""
        client = await self._get_client()
        return await client.incrby(key, amount)
    
    async def close(self) -> None:
        """Cierra la conexión a Redis."""
        if self._client:
            await self._client.close()
            self._client = None


class InMemoryCache(CachePort):
    """
    Implementación en memoria del caché.
    
    Útil para testing y desarrollo sin Redis.
    """
    
    def __init__(self):
        """Inicializa el almacenamiento en memoria."""
        self._storage: Dict[str, Any] = {}
        self._expiry: Dict[str, datetime] = {}
    
    def _is_expired(self, key: str) -> bool:
        """Verifica si una clave ha expirado."""
        if key not in self._expiry:
            return False
        return datetime.utcnow() > self._expiry[key]
    
    def _cleanup_expired(self) -> None:
        """Limpia claves expiradas."""
        now = datetime.utcnow()
        expired_keys = [
            key for key, expiry in self._expiry.items()
            if now > expiry
        ]
        for key in expired_keys:
            self._storage.pop(key, None)
            self._expiry.pop(key, None)
    
    async def get(self, key: str) -> Optional[Any]:
        """Obtiene un valor del caché."""
        if self._is_expired(key):
            self._storage.pop(key, None)
            self._expiry.pop(key, None)
            return None
        
        return self._storage.get(key)
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """Almacena un valor en el caché."""
        self._storage[key] = value
        
        if ttl:
            self._expiry[key] = datetime.utcnow() + timedelta(seconds=ttl)
        elif key in self._expiry:
            del self._expiry[key]
    
    async def delete(self, key: str) -> bool:
        """Elimina un valor del caché."""
        if key in self._storage:
            del self._storage[key]
            self._expiry.pop(key, None)
            return True
        return False
    
    async def exists(self, key: str) -> bool:
        """Verifica si una clave existe."""
        if self._is_expired(key):
            return False
        return key in self._storage
    
    async def clear_pattern(self, pattern: str) -> int:
        """Elimina claves que coincidan con un patrón."""
        import fnmatch
        
        keys_to_delete = [
            key for key in self._storage.keys()
            if fnmatch.fnmatch(key, pattern)
        ]
        
        for key in keys_to_delete:
            del self._storage[key]
            self._expiry.pop(key, None)
        
        return len(keys_to_delete)
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Incrementa un contador."""
        current = self._storage.get(key, 0)
        
        if not isinstance(current, int):
            current = 0
        
        new_value = current + amount
        self._storage[key] = new_value
        return new_value
