import json
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import get_jobs, get_settings_from_request
from app.core.config import Settings
from app.providers.anthropic_provider import AnthropicProvider
from app.repositories.jobs import JobRepository
from app.schemas.jobs import JobEnvelope
from app.schemas.vision import TaxonomyCandidate
from app.services.vision_service import VisionService
from app.utils.images import read_images

router = APIRouter(tags=["AI vision"])


@router.post("/vision/attributes", response_model=JobEnvelope)
async def generate_attributes(
    files: Annotated[list[UploadFile], File(description="Garment source photos")],
    taxonomy_candidates_json: Annotated[str, Form()],
    product_id: Annotated[str | None, Form()] = None,
    settings: Settings = Depends(get_settings_from_request),
    jobs: JobRepository = Depends(get_jobs),
) -> JobEnvelope:
    candidates_raw = json.loads(taxonomy_candidates_json)
    candidates = [TaxonomyCandidate.model_validate(item) for item in candidates_raw]
    images = await read_images(files, settings.max_image_bytes)

    provider = AnthropicProvider(settings)
    try:
        job, result = await VisionService(provider, jobs).run(
            images=images,
            candidates=candidates,
            product_id=product_id,
        )
        return JobEnvelope(job=job, data=result.model_dump(mode="json"))
    finally:
        await provider.close()
