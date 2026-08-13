from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import get_jobs, get_settings_from_request
from app.core.config import Settings
from app.providers.size_ai_provider import SizeAIProvider
from app.repositories.jobs import JobRepository
from app.schemas.jobs import JobEnvelope
from app.services.measurement_service import MeasurementService
from app.utils.images import read_images

router = APIRouter(tags=["AI measurements"])


@router.post("/measurements/generate", response_model=JobEnvelope)
async def generate_measurements(
    files: Annotated[list[UploadFile], File(description="Calibrated garment images")],
    category: Annotated[str | None, Form()] = None,
    product_id: Annotated[str | None, Form()] = None,
    settings: Settings = Depends(get_settings_from_request),
    jobs: JobRepository = Depends(get_jobs),
) -> JobEnvelope:
    images = await read_images(files, settings.max_image_bytes)
    provider = SizeAIProvider(settings)
    job, result = await MeasurementService(provider, jobs).run(
        images=images,
        category=category,
        product_id=product_id,
    )
    return JobEnvelope(job=job, data=result.model_dump(mode="json"))
