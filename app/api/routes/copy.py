from fastapi import APIRouter, Depends

from app.api.dependencies import get_jobs, get_settings_from_request
from app.core.config import Settings
from app.providers.anthropic_provider import AnthropicProvider
from app.repositories.jobs import JobRepository
from app.schemas.copy import CopyGenerateRequest
from app.schemas.jobs import JobEnvelope
from app.services.copy_service import CopyService

router = APIRouter(tags=["AI copy"])


@router.post("/copy/generate", response_model=JobEnvelope)
async def generate_copy(
    payload: CopyGenerateRequest,
    settings: Settings = Depends(get_settings_from_request),
    jobs: JobRepository = Depends(get_jobs),
) -> JobEnvelope:
    provider = AnthropicProvider(settings)
    try:
        job, result = await CopyService(provider, jobs).run(payload)
        return JobEnvelope(job=job, data=result.model_dump(mode="json"))
    finally:
        await provider.close()
