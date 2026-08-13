from app.providers.fal_provider import FalProvider
from app.repositories.jobs import JobRepository
from app.schemas.images import ImageGenerationOptions, ImageGenerationResult
from app.schemas.jobs import AIJob
from app.utils.images import ImagePayload


class ImageService:
    def __init__(self, provider: FalProvider, jobs: JobRepository):
        self.provider = provider
        self.jobs = jobs

    async def run(
        self,
        *,
        image: ImagePayload,
        options: ImageGenerationOptions,
        product_id: str | None,
    ) -> tuple[AIJob, ImageGenerationResult]:
        job = await self.jobs.create(
            job_type="image_generation",
            provider="fal.ai",
            model=options.model,
            product_id=product_id,
        )
        await self.jobs.set_running(job.job_id)
        try:
            result = await self.provider.generate_from_source(image, options)
            await self.jobs.complete(job.job_id, result.model_dump(mode="json"))
        except Exception as exc:
            await self.jobs.fail(job.job_id, str(exc))
            raise
        return (await self.jobs.get(job.job_id)) or job, result
