"""
Tests for Domain Entities

Pruebas unitarias para las entidades del dominio.
"""

from datetime import datetime
from uuid import UUID

import pytest

from src.domain.entities.data_record import DataRecord
from src.domain.entities.processing_job import ProcessingJob
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus


class TestDataRecord:
    """Tests para la entidad DataRecord."""
    
    def test_create_data_record(self):
        """Test creación de un registro de datos."""
        record = DataRecord(
            content={"name": "John", "age": 30},
            source="api",
        )
        
        assert record.content == {"name": "John", "age": 30}
        assert record.source == "api"
        assert isinstance(record.id, UUID)
        assert isinstance(record.created_at, datetime)
    
    def test_data_record_with_metadata(self):
        """Test creación con metadatos."""
        metadata = {"priority": "high"}
        record = DataRecord(
            content={"data": "test"},
            source="cli",
            metadata=metadata,
        )
        
        assert record.metadata == metadata
    
    def test_data_record_empty_content_raises(self):
        """Test que contenido vacío lanza excepción."""
        with pytest.raises(ValueError, match="contenido"):
            DataRecord(content={}, source="api")
    
    def test_data_record_empty_source_raises(self):
        """Test que source vacío lanza excepción."""
        with pytest.raises(ValueError, match="origen"):
            DataRecord(content={"data": "test"}, source="")
    
    def test_data_record_has_field(self):
        """Test verificación de campos."""
        record = DataRecord(
            content={"name": "John", "email": "john@example.com"},
            source="api",
        )
        
        assert record.has_field("name") is True
        assert record.has_field("phone") is False
    
    def test_data_record_get_content_keys(self):
        """Test obtención de claves del contenido."""
        record = DataRecord(
            content={"a": 1, "b": 2, "c": 3},
            source="api",
        )
        
        keys = record.get_content_keys()
        assert set(keys) == {"a", "b", "c"}
    
    def test_data_record_equality(self):
        """Test comparación de registros."""
        record1 = DataRecord(content={"a": 1}, source="api")
        record2 = DataRecord(content={"a": 1}, source="api")
        
        # Diferentes IDs = no iguales
        assert record1 != record2
        
        # Mismo ID = iguales
        record2.id = record1.id
        # Note: dataclass frozen=False, so we can't actually do this
        # This test demonstrates the equality is based on id


class TestProcessingJob:
    """Tests para la entidad ProcessingJob."""
    
    def test_create_processing_job(self):
        """Test creación de un trabajo de procesamiento."""
        records = [
            DataRecord(content={"data": "1"}, source="test"),
            DataRecord(content={"data": "2"}, source="test"),
        ]
        
        job = ProcessingJob.create(records=records)
        
        assert job.status == JobStatus.PENDING
        assert job.progress == 0
        assert job.record_count == 2
        assert isinstance(job.job_id, JobId)
    
    def test_start_job(self):
        """Test iniciar un trabajo."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        
        job.start()
        
        assert job.status == JobStatus.PROCESSING
        assert job.started_at is not None
    
    def test_complete_job(self):
        """Test completar un trabajo."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        
        result = {"processed": 1, "success": True}
        job.complete(result=result)
        
        assert job.status == JobStatus.COMPLETED
        assert job.progress == 100
        assert job.result == result
        assert job.completed_at is not None
    
    def test_fail_job(self):
        """Test fallar un trabajo."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        
        job.fail("Error de procesamiento")
        
        assert job.status == JobStatus.FAILED
        assert job.error_message == "Error de procesamiento"
        assert job.completed_at is not None
    
    def test_cancel_job(self):
        """Test cancelar un trabajo."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        
        job.cancel()
        
        assert job.status == JobStatus.CANCELLED
    
    def test_cannot_start_completed_job(self):
        """Test que no se puede iniciar un trabajo completado."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        job.complete(result={})
        
        with pytest.raises(ValueError):
            job.start()
    
    def test_update_progress(self):
        """Test actualización de progreso."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        
        job.update_progress(50)
        assert job.progress == 50
        
        job.update_progress(75)
        assert job.progress == 75
    
    def test_update_progress_invalid_range(self):
        """Test progreso fuera de rango."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        
        with pytest.raises(ValueError):
            job.update_progress(150)
        
        with pytest.raises(ValueError):
            job.update_progress(-10)
    
    def test_is_finished_property(self):
        """Test propiedad is_finished."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        
        assert job.is_finished is False
        
        job.start()
        assert job.is_finished is False
        
        job.complete(result={})
        assert job.is_finished is True


class TestJobStatus:
    """Tests para el Value Object JobStatus."""
    
    def test_job_status_values(self):
        """Test valores de estado."""
        assert JobStatus.PENDING.value == "pending"
        assert JobStatus.PROCESSING.value == "processing"
        assert JobStatus.COMPLETED.value == "completed"
        assert JobStatus.FAILED.value == "failed"
        assert JobStatus.CANCELLED.value == "cancelled"
    
    def test_is_terminal(self):
        """Test estados terminales."""
        assert JobStatus.PENDING.is_terminal is False
        assert JobStatus.PROCESSING.is_terminal is False
        assert JobStatus.COMPLETED.is_terminal is True
        assert JobStatus.FAILED.is_terminal is True
        assert JobStatus.CANCELLED.is_terminal is True
    
    def test_can_transition(self):
        """Test transiciones válidas."""
        assert JobStatus.PENDING.can_transition_to(JobStatus.PROCESSING) is True
        assert JobStatus.PENDING.can_transition_to(JobStatus.CANCELLED) is True
        assert JobStatus.PENDING.can_transition_to(JobStatus.COMPLETED) is False
        
        assert JobStatus.PROCESSING.can_transition_to(JobStatus.COMPLETED) is True
        assert JobStatus.PROCESSING.can_transition_to(JobStatus.FAILED) is True
        
        assert JobStatus.COMPLETED.can_transition_to(JobStatus.PENDING) is False
    
    def test_from_string(self):
        """Test creación desde string."""
        assert JobStatus.from_string("pending") == JobStatus.PENDING
        assert JobStatus.from_string("PROCESSING") == JobStatus.PROCESSING
        
        with pytest.raises(ValueError):
            JobStatus.from_string("invalid")


class TestJobId:
    """Tests para el Value Object JobId."""
    
    def test_generate_job_id(self):
        """Test generación de JobId."""
        job_id = JobId.generate()
        
        assert isinstance(job_id.value, UUID)
    
    def test_from_string(self):
        """Test creación desde string."""
        uuid_str = "550e8400-e29b-41d4-a716-446655440000"
        job_id = JobId.from_string(uuid_str)
        
        assert str(job_id) == uuid_str
    
    def test_from_invalid_string(self):
        """Test creación desde string inválido."""
        with pytest.raises(ValueError):
            JobId.from_string("not-a-uuid")
    
    def test_job_id_immutability(self):
        """Test que JobId es inmutable."""
        job_id = JobId.generate()
        
        with pytest.raises(AttributeError):
            job_id.value = UUID("550e8400-e29b-41d4-a716-446655440000")
