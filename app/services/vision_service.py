from app.providers.anthropic_provider import AnthropicProvider
from app.repositories.jobs import JobRepository
from app.schemas.jobs import AIJob
from app.schemas.vision import ProductVisionResult, TaxonomyCandidate
from app.utils.images import ImagePayload


class VisionService:
    def __init__(self, provider: AnthropicProvider, jobs: JobRepository):
        self.provider = provider
        self.jobs = jobs

    async def run(
        self,
        *,
        images: list[ImagePayload],
        candidates: list[TaxonomyCandidate],
        product_id: str | None,
    ) -> tuple[AIJob, ProductVisionResult]:
        job = await self.jobs.create(
            job_type="vision_attributes",
            provider="anthropic",
            model=self.provider.settings.anthropic_vision_model,
            product_id=product_id,
        )
        await self.jobs.set_running(job.job_id)
        try:
            result = await self.provider.analyze_product(images, candidates)
            await self.jobs.complete(job.job_id, result.model_dump(mode="json"))
        except Exception as exc:
            await self.jobs.fail(job.job_id, str(exc))
            raise
        return (await self.jobs.get(job.job_id)) or job, result
