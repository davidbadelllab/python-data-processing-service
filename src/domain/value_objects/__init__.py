"""
Domain Value Objects

Objetos de valor inmutables que representan conceptos del dominio sin identidad propia.
"""

from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus

__all__ = ["JobId", "JobStatus"]
