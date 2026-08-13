from fastapi import Request

from app.core.config import Settings
from app.repositories.jobs import JobRepository


def get_settings_from_request(request: Request) -> Settings:
    return request.app.state.settings


def get_jobs(request: Request) -> JobRepository:
    return JobRepository(request.app.state.db.ai_jobs)
