"""
Cache Module

Módulo de caché con adaptadores.
"""

from src.infrastructure.cache.redis_cache import RedisCache, InMemoryCache

__all__ = ["RedisCache", "InMemoryCache"]
