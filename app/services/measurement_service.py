from app.providers.size_ai_provider import SizeAIProvider
from app.repositories.jobs import JobRepository
from app.schemas.jobs import AIJob
from app.schemas.measurements import MeasurementResult
from app.utils.images import ImagePayload


class MeasurementService:
    def __init__(self, provider: SizeAIProvider, jobs: JobRepository):
        self.provider = provider
        self.jobs = jobs

    async def run(
        self,
        *,
        images: list[ImagePayload],
        product_id: str | None,
        category: str | None,
    ) -> tuple[AIJob, MeasurementResult]:
        job = await self.jobs.create(
            job_type="garment_measurement",
            provider="size-ai",
            model=None,
            product_id=product_id,
        )
        await self.jobs.set_running(job.job_id)
        try:
            result = await self.provider.measure(images, category)
            await self.jobs.complete(job.job_id, result.model_dump(mode="json"))
        except Exception as exc:
            await self.jobs.fail(job.job_id, str(exc))
            raise
        return (await self.jobs.get(job.job_id)) or job, result
