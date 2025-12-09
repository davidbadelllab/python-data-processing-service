"""
Domain Layer

El núcleo de la aplicación que contiene la lógica de negocio pura.
Esta capa es independiente de cualquier framework o tecnología externa.
"""

from src.domain.entities.data_record import DataRecord
from src.domain.entities.processing_job import ProcessingJob
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus

__all__ = [
    "DataRecord",
    "ProcessingJob",
    "JobId",
    "JobStatus",
]
