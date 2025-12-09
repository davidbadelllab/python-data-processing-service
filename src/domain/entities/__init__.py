"""
Domain Entities

Entidades del dominio que representan conceptos de negocio con identidad única.
"""

from src.domain.entities.data_record import DataRecord
from src.domain.entities.processing_job import ProcessingJob

__all__ = ["DataRecord", "ProcessingJob"]
