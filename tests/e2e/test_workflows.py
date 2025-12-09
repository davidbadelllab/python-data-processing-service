"""
End-to-End Tests

Pruebas de flujos completos del sistema.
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
class TestCompleteWorkflow:
    """Tests de flujos de trabajo completos."""
    
    async def test_full_job_lifecycle(self, client: AsyncClient):
        """
        Test del ciclo de vida completo de un trabajo:
        1. Crear trabajo
        2. Consultar estado
        3. Cancelar trabajo
        4. Verificar cancelación
        """
        # 1. Crear trabajo
        create_payload = {
            "records": [
                {"id": 1, "name": "Record 1", "value": 100},
                {"id": 2, "name": "Record 2", "value": 200},
                {"id": 3, "name": "Record 3", "value": 300},
            ],
            "source": "e2e-test",
            "processing_type": "transformation",
            "metadata": {"test": True, "environment": "e2e"}
        }
        
        create_response = await client.post("/api/v1/jobs/", json=create_payload)
        assert create_response.status_code == 201
        
        job_data = create_response.json()
        job_id = job_data["job_id"]
        assert job_data["status"] == "pending"
        
        # 2. Consultar estado
        status_response = await client.get(f"/api/v1/jobs/{job_id}")
        assert status_response.status_code == 200
        
        status_data = status_response.json()
        assert status_data["job_id"] == job_id
        assert status_data["status"] == "pending"
        assert status_data["progress"] == 0
        
        # 3. Cancelar trabajo
        cancel_response = await client.post(
            f"/api/v1/jobs/{job_id}/cancel",
            json={"reason": "E2E test cancellation"}
        )
        assert cancel_response.status_code == 200
        
        cancel_data = cancel_response.json()
        assert cancel_data["status"] == "cancelled"
        
        # 4. Verificar que está cancelado
        final_response = await client.get(f"/api/v1/jobs/{job_id}")
        assert final_response.status_code == 200
        
        final_data = final_response.json()
        assert final_data["status"] == "cancelled"
    
    async def test_multiple_jobs_creation(self, client: AsyncClient):
        """Test creación de múltiples trabajos."""
        job_ids = []
        
        # Crear varios trabajos
        for i in range(5):
            payload = {
                "records": [{"batch": i, "data": f"record_{j}"} for j in range(10)],
                "source": f"e2e-batch-{i}",
            }
            
            response = await client.post("/api/v1/jobs/", json=payload)
            assert response.status_code == 201
            job_ids.append(response.json()["job_id"])
        
        # Verificar que todos existen
        for job_id in job_ids:
            response = await client.get(f"/api/v1/jobs/{job_id}")
            assert response.status_code == 200
        
        # Los IDs deben ser únicos
        assert len(job_ids) == len(set(job_ids))
    
    async def test_api_validation(self, client: AsyncClient):
        """Test validaciones de la API."""
        # Sin records
        response = await client.post("/api/v1/jobs/", json={
            "source": "test"
        })
        assert response.status_code == 422
        
        # Sin source
        response = await client.post("/api/v1/jobs/", json={
            "records": [{"data": "test"}]
        })
        assert response.status_code == 422
        
        # Job ID inválido
        response = await client.get("/api/v1/jobs/not-a-uuid")
        assert response.status_code == 400
