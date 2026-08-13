from app.providers.anthropic_provider import AnthropicProvider
from app.repositories.jobs import JobRepository
from app.schemas.copy import CopyGenerateRequest, CopyGenerateResult
from app.schemas.jobs import AIJob


class CopyService:
    def __init__(self, provider: AnthropicProvider, jobs: JobRepository):
        self.provider = provider
        self.jobs = jobs

    async def run(self, request: CopyGenerateRequest) -> tuple[AIJob, CopyGenerateResult]:
        job = await self.jobs.create(
            job_type="copy_seo",
            provider="anthropic",
            model=self.provider.settings.anthropic_copy_model,
            product_id=request.product_id,
        )
        await self.jobs.set_running(job.job_id)
        try:
            result = await self.provider.generate_copy(request)
            await self.jobs.complete(job.job_id, result.model_dump(mode="json"))
        except Exception as exc:
            await self.jobs.fail(job.job_id, str(exc))
            raise
        return (await self.jobs.get(job.job_id)) or job, result
