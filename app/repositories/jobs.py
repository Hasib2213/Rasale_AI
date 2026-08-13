from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from pymongo.asynchronous.collection import AsyncCollection

from app.schemas.jobs import AIJob, JobStatus


class JobRepository:
    def __init__(self, collection: AsyncCollection):
        self.collection = collection

    async def create(
        self,
        *,
        job_type: str,
        provider: str,
        model: str | None,
        product_id: str | None,
    ) -> AIJob:
        now = datetime.now(UTC)
        job = AIJob(
            job_id=str(uuid4()),
            job_type=job_type,
            product_id=product_id,
            status=JobStatus.queued,
            provider=provider,
            model=model,
            created_at=now,
            updated_at=now,
        )
        await self.collection.insert_one(job.model_dump(mode="python"))
        return job

    async def set_running(self, job_id: str) -> None:
        await self._update(job_id, {"status": JobStatus.running})

    async def complete(self, job_id: str, result: dict[str, Any]) -> None:
        await self._update(job_id, {"status": JobStatus.completed, "result": result})

    async def fail(self, job_id: str, error: str) -> None:
        await self._update(job_id, {"status": JobStatus.failed, "error": error})

    async def get(self, job_id: str) -> AIJob | None:
        doc = await self.collection.find_one({"job_id": job_id}, {"_id": 0})
        return AIJob.model_validate(doc) if doc else None

    async def _update(self, job_id: str, values: dict[str, Any]) -> None:
        values["updated_at"] = datetime.now(UTC)
        await self.collection.update_one({"job_id": job_id}, {"$set": values})
