"""
Jobs Router

Endpoints REST para gestión de trabajos de procesamiento.
"""

from typing import Annotated, Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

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
from src.domain.exceptions.domain_exceptions import (
    EntityNotFoundException,
    InvalidJobStateException,
)
from src.infrastructure.api.dependencies import (
    get_process_data_use_case,
    get_job_status_use_case,
    get_cancel_job_use_case,
)


router = APIRouter(prefix="/jobs", tags=["Jobs"])


# Request/Response Models
class CreateJobRequest(BaseModel):
    """Request para crear un trabajo de procesamiento."""
    
    records: List[Dict[str, Any]] = Field(
        ...,
        description="Lista de registros a procesar",
        min_length=1
    )
    source: str = Field(
        ...,
        description="Origen de los datos",
        min_length=1
    )
    processing_type: str = Field(
        default="transformation",
        description="Tipo de procesamiento"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Metadatos adicionales"
    )
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "records": [
                    {"name": "John", "age": 30},
                    {"name": "Jane", "age": 25}
                ],
                "source": "api",
                "processing_type": "transformation",
                "metadata": {"priority": "high"}
            }
        }
    }


class JobResponse(BaseModel):
    """Response con información de un trabajo."""
    
    job_id: str
    status: str
    message: str


class JobStatusResponse(BaseModel):
    """Response con el estado detallado de un trabajo."""
    
    job_id: str
    status: str
    progress: int
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    error_message: Optional[str]
    result: Optional[Dict[str, Any]]
    duration_seconds: Optional[float]


class CancelJobRequestModel(BaseModel):
    """Request para cancelar un trabajo."""
    
    reason: Optional[str] = Field(
        default=None,
        description="Razón de la cancelación"
    )


class CancelJobResponse(BaseModel):
    """Response de cancelación de trabajo."""
    
    job_id: str
    status: str
    message: str
    was_processing: bool


# Endpoints
@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear trabajo de procesamiento",
    description="Crea un nuevo trabajo de procesamiento de datos"
)
async def create_job(
    request: CreateJobRequest,
    use_case: Annotated[ProcessDataUseCase, Depends(get_process_data_use_case)],
) -> JobResponse:
    """Crea un nuevo trabajo de procesamiento."""
    result = await use_case.execute(
        ProcessDataRequest(
            records=request.records,
            source=request.source,
            processing_type=request.processing_type,
            metadata=request.metadata,
        )
    )
    
    return JobResponse(
        job_id=result.job_id,
        status=result.status,
        message=result.message,
    )


@router.get(
    "/{job_id}",
    response_model=JobStatusResponse,
    summary="Obtener estado del trabajo",
    description="Obtiene el estado actual de un trabajo de procesamiento"
)
async def get_job_status(
    job_id: str,
    use_case: Annotated[GetJobStatusUseCase, Depends(get_job_status_use_case)],
) -> JobStatusResponse:
    """Obtiene el estado de un trabajo."""
    try:
        result = await use_case.execute(GetJobStatusRequest(job_id=job_id))
        
        return JobStatusResponse(
            job_id=result.job_id,
            status=result.status,
            progress=result.progress,
            created_at=result.created_at,
            started_at=result.started_at,
            completed_at=result.completed_at,
            error_message=result.error_message,
            result=result.result,
            duration_seconds=result.duration_seconds,
        )
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.to_dict()
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "INVALID_JOB_ID", "message": str(e)}
        )


@router.post(
    "/{job_id}/cancel",
    response_model=CancelJobResponse,
    summary="Cancelar trabajo",
    description="Cancela un trabajo de procesamiento en curso"
)
async def cancel_job(
    job_id: str,
    request: CancelJobRequestModel,
    use_case: Annotated[CancelJobUseCase, Depends(get_cancel_job_use_case)],
) -> CancelJobResponse:
    """Cancela un trabajo de procesamiento."""
    try:
        result = await use_case.execute(
            CancelJobRequest(job_id=job_id, reason=request.reason)
        )
        
        return CancelJobResponse(
            job_id=result.job_id,
            status=result.status,
            message=result.message,
            was_processing=result.was_processing,
        )
    except EntityNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.to_dict()
        )
    except InvalidJobStateException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=e.to_dict()
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "INVALID_REQUEST", "message": str(e)}
        )
