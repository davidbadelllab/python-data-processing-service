"""
Database Manager

Gestión de conexiones a la base de datos usando SQLAlchemy.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.infrastructure.config.settings import Settings


class Base(DeclarativeBase):
    """Clase base para modelos SQLAlchemy."""
    pass


class DatabaseManager:
    """
    Gestor de base de datos.
    
    Proporciona manejo de conexiones y sesiones para SQLAlchemy async.
    """
    
    def __init__(self, settings: Settings | None = None):
        """
        Args:
            settings: Configuración de la aplicación
        """
        self._settings = settings or Settings()
        self._engine = create_async_engine(
            self._settings.database_url,
            echo=self._settings.debug,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    
    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Context manager para obtener una sesión de base de datos.
        
        Yields:
            Sesión de base de datos
            
        Example:
            async with db.session() as session:
                result = await session.execute(query)
        """
        session = self._session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
    
    async def create_tables(self) -> None:
        """Crea todas las tablas en la base de datos."""
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self) -> None:
        """Elimina todas las tablas de la base de datos."""
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    async def health_check(self) -> bool:
        """
        Verifica la conexión a la base de datos.
        
        Returns:
            True si la conexión es exitosa
        """
        try:
            async with self._engine.connect() as conn:
                await conn.execute("SELECT 1")
            return True
        except Exception:
            return False
    
    async def close(self) -> None:
        """Cierra el pool de conexiones."""
        await self._engine.dispose()
