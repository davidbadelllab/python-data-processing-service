"""
Job Model

Modelo SQLAlchemy para persistencia de trabajos de procesamiento.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import JSON, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.persistence.database import Base
from src.domain.entities.processing_job import ProcessingJob
from src.domain.entities.data_record import DataRecord
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus


class JobModel(Base):
    """
    Modelo de base de datos para trabajos de procesamiento.
    
    Mapea la entidad ProcessingJob a la tabla de base de datos.
    """
    
    __tablename__ = "processing_jobs"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    progress: Mapped[int] = mapped_column(Integer, default=0)
    records_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=True)
    result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    def to_entity(self) -> ProcessingJob:
        """
        Convierte el modelo a entidad del dominio.
        
        Returns:
            Entidad ProcessingJob
        """
        # Reconstruir registros desde JSON
        records: List[DataRecord] = []
        if self.records_data:
            for record_data in self.records_data.get("records", []):
                records.append(
                    DataRecord(
                        id=UUID(record_data["id"]),
                        content=record_data["content"],
                        source=record_data["source"],
                        created_at=datetime.fromisoformat(record_data["created_at"]),
                        metadata=record_data.get("metadata", {}),
                    )
                )
        
        return ProcessingJob(
            job_id=JobId.from_string(self.id),
            status=JobStatus.from_string(self.status),
            records=records,
            progress=self.progress,
            result=self.result,
            metadata=self.metadata or {},
            error_message=self.error_message,
            created_at=self.created_at,
            started_at=self.started_at,
            completed_at=self.completed_at,
        )
    
    @classmethod
    def from_entity(cls, job: ProcessingJob) -> "JobModel":
        """
        Crea un modelo desde una entidad del dominio.
        
        Args:
            job: Entidad ProcessingJob
            
        Returns:
            Instancia del modelo
        """
        # Serializar registros a JSON
        records_data = {
            "records": [
                {
                    "id": str(record.id),
                    "content": record.content,
                    "source": record.source,
                    "created_at": record.created_at.isoformat(),
                    "metadata": record.metadata,
                }
                for record in job.records
            ]
        }
        
        return cls(
            id=str(job.job_id),
            status=job.status.value,
            progress=job.progress,
            records_data=records_data,
            result=job.result,
            metadata=job.metadata,
            error_message=job.error_message,
            created_at=job.created_at,
            started_at=job.started_at,
            completed_at=job.completed_at,
        )
