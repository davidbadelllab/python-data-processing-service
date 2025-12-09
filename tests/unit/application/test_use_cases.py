"""
Tests for Use Cases

Pruebas unitarias para los casos de uso de la aplicación.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from src.application.use_cases.process_data import (
    ProcessDataUseCase,
    ProcessDataRequest,
)
from src.application.use_cases.get_job_status import (
    GetJobStatusUseCase,
    GetJobStatusRequest,
)
from src.application.use_cases.cancel_job import (
    CancelJobUseCase,
    CancelJobRequest,
)
from src.domain.entities.processing_job import ProcessingJob
from src.domain.entities.data_record import DataRecord
from src.domain.value_objects.job_id import JobId
from src.domain.value_objects.job_status import JobStatus
from src.domain.exceptions.domain_exceptions import EntityNotFoundException


@pytest.fixture
def mock_job_repository():
    """Mock del repositorio de trabajos."""
    return AsyncMock()


@pytest.fixture
def mock_cache():
    """Mock del servicio de caché."""
    return AsyncMock()


@pytest.fixture
def mock_notification():
    """Mock del servicio de notificaciones."""
    return AsyncMock()


@pytest.fixture
def mock_processor_service():
    """Mock del servicio de procesamiento."""
    return MagicMock()


class TestProcessDataUseCase:
    """Tests para el caso de uso ProcessData."""
    
    @pytest.mark.asyncio
    async def test_execute_creates_job(
        self,
        mock_job_repository,
        mock_cache,
        mock_notification,
        mock_processor_service,
    ):
        """Test que execute crea un trabajo correctamente."""
        use_case = ProcessDataUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
            notification=mock_notification,
            processor_service=mock_processor_service,
        )
        
        request = ProcessDataRequest(
            records=[{"name": "test", "value": 1}],
            source="api",
            processing_type="transformation",
        )
        
        result = await use_case.execute(request)
        
        assert result.status == "pending"
        assert "1 registros" in result.message
        mock_job_repository.save.assert_called_once()
        mock_cache.set.assert_called_once()
        mock_notification.notify.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_with_multiple_records(
        self,
        mock_job_repository,
        mock_cache,
        mock_notification,
        mock_processor_service,
    ):
        """Test con múltiples registros."""
        use_case = ProcessDataUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
            notification=mock_notification,
            processor_service=mock_processor_service,
        )
        
        request = ProcessDataRequest(
            records=[
                {"id": 1},
                {"id": 2},
                {"id": 3},
            ],
            source="batch",
        )
        
        result = await use_case.execute(request)
        
        assert "3 registros" in result.message


class TestGetJobStatusUseCase:
    """Tests para el caso de uso GetJobStatus."""
    
    @pytest.mark.asyncio
    async def test_execute_returns_job_status(
        self,
        mock_job_repository,
        mock_cache,
    ):
        """Test que retorna el estado del trabajo."""
        # Crear trabajo de prueba
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        
        mock_job_repository.get_by_id.return_value = job
        mock_cache.get.return_value = None
        
        use_case = GetJobStatusUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
        )
        
        request = GetJobStatusRequest(job_id=str(job.job_id))
        result = await use_case.execute(request)
        
        assert result.job_id == str(job.job_id)
        assert result.status == "pending"
        assert result.progress == 0
    
    @pytest.mark.asyncio
    async def test_execute_job_not_found(
        self,
        mock_job_repository,
        mock_cache,
    ):
        """Test cuando el trabajo no existe."""
        mock_job_repository.get_by_id.return_value = None
        mock_cache.get.return_value = None
        
        use_case = GetJobStatusUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
        )
        
        job_id = str(JobId.generate())
        request = GetJobStatusRequest(job_id=job_id)
        
        with pytest.raises(EntityNotFoundException):
            await use_case.execute(request)


class TestCancelJobUseCase:
    """Tests para el caso de uso CancelJob."""
    
    @pytest.mark.asyncio
    async def test_cancel_pending_job(
        self,
        mock_job_repository,
        mock_cache,
        mock_notification,
    ):
        """Test cancelación de trabajo pendiente."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        
        mock_job_repository.get_by_id.return_value = job
        
        use_case = CancelJobUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
            notification=mock_notification,
        )
        
        request = CancelJobRequest(
            job_id=str(job.job_id),
            reason="Test cancellation",
        )
        
        result = await use_case.execute(request)
        
        assert result.status == "cancelled"
        assert result.was_processing is False
        mock_job_repository.save.assert_called_once()
        mock_notification.notify.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_cancel_processing_job(
        self,
        mock_job_repository,
        mock_cache,
        mock_notification,
    ):
        """Test cancelación de trabajo en procesamiento."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()  # Poner en procesamiento
        
        mock_job_repository.get_by_id.return_value = job
        
        use_case = CancelJobUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
            notification=mock_notification,
        )
        
        request = CancelJobRequest(job_id=str(job.job_id))
        result = await use_case.execute(request)
        
        assert result.was_processing is True
    
    @pytest.mark.asyncio
    async def test_cancel_completed_job_fails(
        self,
        mock_job_repository,
        mock_cache,
        mock_notification,
    ):
        """Test que no se puede cancelar un trabajo completado."""
        job = ProcessingJob.create(
            records=[DataRecord(content={"data": "test"}, source="test")]
        )
        job.start()
        job.complete(result={})  # Completar el trabajo
        
        mock_job_repository.get_by_id.return_value = job
        
        use_case = CancelJobUseCase(
            job_repository=mock_job_repository,
            cache=mock_cache,
            notification=mock_notification,
        )
        
        request = CancelJobRequest(job_id=str(job.job_id))
        
        from src.domain.exceptions.domain_exceptions import InvalidJobStateException
        with pytest.raises(InvalidJobStateException):
            await use_case.execute(request)
