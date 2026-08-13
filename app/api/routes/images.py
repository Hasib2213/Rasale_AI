from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import get_jobs, get_settings_from_request
from app.core.config import Settings
from app.providers.fal_provider import FalProvider
from app.repositories.jobs import JobRepository
from app.schemas.images import HTMLImageModel, ImageGenerationOptions
from app.schemas.jobs import JobEnvelope
from app.services.image_service import ImageService
from app.utils.images import read_image

router = APIRouter(tags=["AI images"])


@router.post("/images/generate", response_model=JobEnvelope)
async def generate_image(
    file: Annotated[UploadFile, File(description="Source garment image")],
    shot_name: Annotated[str, Form()],
    model: Annotated[HTMLImageModel, Form()],
    prompt: Annotated[str, Form()],
    image_size: Annotated[str, Form()] = "portrait_4_3",
    output_format: Annotated[Literal["jpeg", "png", "webp"], Form()] = "webp",
    product_id: Annotated[str | None, Form()] = None,
    settings: Settings = Depends(get_settings_from_request),
    jobs: JobRepository = Depends(get_jobs),
) -> JobEnvelope:
    image = await read_image(file, settings.max_image_bytes)
    options = ImageGenerationOptions(
        shot_name=shot_name,
        model=model,
        prompt=prompt,
        image_size=image_size,
        output_format=output_format,
    )
    provider = FalProvider(settings)
    job, result = await ImageService(provider, jobs).run(
        image=image,
        options=options,
        product_id=product_id,
    )
    return JobEnvelope(job=job, data=result.model_dump(mode="json"))
