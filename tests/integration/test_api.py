"""
API Integration Tests

Pruebas de integración para la API REST.
"""

import pytest
from httpx import AsyncClient, ASGITransport

from src.infrastructure.api.main import app


@pytest.fixture
async def client():
    """Cliente HTTP para testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
class TestHealthEndpoint:
    """Tests para el endpoint de health."""
    
    async def test_health_check(self, client: AsyncClient):
        """Test endpoint de salud."""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "data-processing-service"


@pytest.mark.asyncio
class TestJobsEndpoint:
    """Tests para los endpoints de jobs."""
    
    async def test_create_job(self, client: AsyncClient):
        """Test crear un trabajo."""
        payload = {
            "records": [{"name": "test", "value": 1}],
            "source": "api-test",
            "processing_type": "transformation",
        }
        
        response = await client.post("/api/v1/jobs/", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "pending"
    
    async def test_create_job_empty_records(self, client: AsyncClient):
        """Test crear trabajo sin registros."""
        payload = {
            "records": [],
            "source": "api-test",
        }
        
        response = await client.post("/api/v1/jobs/", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    async def test_get_job_status(self, client: AsyncClient):
        """Test obtener estado de trabajo."""
        # Primero crear un trabajo
        create_payload = {
            "records": [{"data": "test"}],
            "source": "api-test",
        }
        create_response = await client.post("/api/v1/jobs/", json=create_payload)
        job_id = create_response.json()["job_id"]
        
        # Luego consultar su estado
        response = await client.get(f"/api/v1/jobs/{job_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job_id
        assert data["status"] == "pending"
    
    async def test_get_nonexistent_job(self, client: AsyncClient):
        """Test obtener trabajo que no existe."""
        fake_id = "550e8400-e29b-41d4-a716-446655440000"
        
        response = await client.get(f"/api/v1/jobs/{fake_id}")
        
        assert response.status_code == 404
    
    async def test_cancel_job(self, client: AsyncClient):
        """Test cancelar un trabajo."""
        # Crear trabajo
        create_payload = {
            "records": [{"data": "test"}],
            "source": "api-test",
        }
        create_response = await client.post("/api/v1/jobs/", json=create_payload)
        job_id = create_response.json()["job_id"]
        
        # Cancelar
        cancel_payload = {"reason": "Testing cancellation"}
        response = await client.post(
            f"/api/v1/jobs/{job_id}/cancel",
            json=cancel_payload
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cancelled"
