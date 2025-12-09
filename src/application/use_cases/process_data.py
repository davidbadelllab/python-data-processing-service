"""
Process Data Use Case

Caso de uso para iniciar y ejecutar el procesamiento de datos.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from src.domain.entities.data_record import DataRecord
from src.domain.entities.processing_job import ProcessingJob
from src.domain.services.data_processor import (
    DataProcessorService,
    TransformationStrategy,
)
from src.domain.value_objects.job_id import JobId
from src.application.ports.output.job_repository_port import JobRepositoryPort
from src.application.ports.output.cache_port import CachePort
from src.application.ports.output.notification_port import NotificationPort
from src.application.dto.job_dto import JobDTO, CreateJobDTO


@dataclass
class ProcessDataRequest:
    """Request para el caso de uso de procesamiento de datos."""
    
    records: List[Dict[str, Any]]
    source: str
    processing_type: str = "transformation"
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ProcessDataResponse:
    """Response del caso de uso de procesamiento de datos."""
    
    job_id: str
    status: str
    message: str


class ProcessDataUseCase:
    """
    Caso de uso para procesar datos.
    
    Orquesta la creación de un trabajo de procesamiento,
    la ejecución del procesamiento y la notificación de resultados.
    """
    
    def __init__(
        self,
        job_repository: JobRepositoryPort,
        cache: CachePort,
        notification: NotificationPort,
        processor_service: DataProcessorService,
    ):
        """
        Args:
            job_repository: Puerto de repositorio de trabajos
            cache: Puerto de caché
            notification: Puerto de notificaciones
            processor_service: Servicio de procesamiento del dominio
        """
        self._job_repository = job_repository
        self._cache = cache
        self._notification = notification
        self._processor_service = processor_service
    
    async def execute(self, request: ProcessDataRequest) -> ProcessDataResponse:
        """
        Ejecuta el caso de uso de procesamiento de datos.
        
        Args:
            request: Datos de la solicitud
            
        Returns:
            Respuesta con información del trabajo creado
        """
        # Crear registros de datos
        data_records = [
            DataRecord(
                content=record,
                source=request.source,
                metadata=request.metadata
            )
            for record in request.records
        ]
        
        # Crear trabajo de procesamiento
        job = ProcessingJob.create(
            records=data_records,
            metadata={
                "processing_type": request.processing_type,
                **(request.metadata or {})
            }
        )
        
        # Persistir el trabajo
        await self._job_repository.save(job)
        
        # Cachear el estado inicial
        await self._cache.set(
            key=f"job:{job.job_id}:status",
            value=job.status.value,
            ttl=3600
        )
        
        # Notificar creación del trabajo
        await self._notification.notify(
            event_type="job_created",
            payload={
                "job_id": str(job.job_id),
                "record_count": job.record_count
            }
        )
        
        return ProcessDataResponse(
            job_id=str(job.job_id),
            status=job.status.value,
            message=f"Trabajo de procesamiento creado con {job.record_count} registros"
        )
    
    async def execute_sync(self, request: ProcessDataRequest) -> ProcessDataResponse:
        """
        Ejecuta el procesamiento de forma síncrona (para trabajos pequeños).
        
        Args:
            request: Datos de la solicitud
            
        Returns:
            Respuesta con resultado del procesamiento
        """
        # Crear registros
        data_records = [
            DataRecord(content=record, source=request.source)
            for record in request.records
        ]
        
        # Crear trabajo
        job = ProcessingJob.create(records=data_records)
        
        # Iniciar procesamiento
        job.start()
        
        try:
            # Configurar estrategia de procesamiento
            strategy = TransformationStrategy(transformations={})
            self._processor_service.set_strategy(strategy)
            
            # Procesar
            def update_progress(current: int, total: int) -> None:
                progress = int((current / total) * 100)
                job.update_progress(progress)
            
            result = self._processor_service.process_records(
                records=data_records,
                on_progress=update_progress
            )
            
            # Completar trabajo
            job.complete(result={
                "total_records": result.total_records,
                "processed_records": result.processed_records,
                "failed_records": result.failed_records,
                "success_rate": result.success_rate
            })
            
            # Persistir
            await self._job_repository.save(job)
            
            return ProcessDataResponse(
                job_id=str(job.job_id),
                status=job.status.value,
                message=f"Procesamiento completado: {result.processed_records}/{result.total_records} registros"
            )
            
        except Exception as e:
            job.fail(str(e))
            await self._job_repository.save(job)
            
            return ProcessDataResponse(
                job_id=str(job.job_id),
                status=job.status.value,
                message=f"Error en procesamiento: {str(e)}"
            )
