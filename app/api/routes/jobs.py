from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_jobs
from app.repositories.jobs import JobRepository
from app.schemas.jobs import AIJob

router = APIRouter(tags=["AI jobs"])


@router.get("/jobs/{job_id}", response_model=AIJob)
async def get_job(job_id: str, jobs: JobRepository = Depends(get_jobs)) -> AIJob:
    job = await jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI job not found")
    return job
