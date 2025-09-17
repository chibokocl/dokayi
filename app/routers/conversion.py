from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import ConversionRequest, ConversionResponse, ConversionJob
from app.services import ConversionService

router = APIRouter(prefix="/conversion", tags=["conversion"])


@router.post("/start", response_model=ConversionResponse, status_code=status.HTTP_202_ACCEPTED)
def start_conversion(
    conversion_request: ConversionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start document conversion process"""
    service = ConversionService(db)
    
    # Start conversion job
    job = service.start_conversion(conversion_request)
    
    return ConversionResponse(
        job_id=job.id,
        status=job.status,
        message="Conversion job started successfully"
    )


@router.get("/jobs/{job_id}", response_model=ConversionJob)
def get_conversion_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Get conversion job status"""
    service = ConversionService(db)
    job = service.get_conversion_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversion job not found"
        )
    return job


@router.get("/dissertations/{dissertation_id}/jobs", response_model=List[ConversionJob])
def get_dissertation_conversion_jobs(
    dissertation_id: int,
    db: Session = Depends(get_db)
):
    """Get all conversion jobs for a dissertation"""
    service = ConversionService(db)
    return service.get_conversion_jobs(dissertation_id)
