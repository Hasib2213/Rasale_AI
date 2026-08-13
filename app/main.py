from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.api.routes import copy, images, jobs, measurements, vision
from app.core.config import get_settings
from app.core.errors import AIServiceError
from app.db.mongo import close_mongo, connect_mongo

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    client, db = await connect_mongo(settings)
    app.state.settings = settings
    app.state.mongo_client = client
    app.state.db = db
    yield
    await close_mongo(client)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(AIServiceError)
async def ai_error_handler(_: Request, exc: AIServiceError) -> ORJSONResponse:
    return ORJSONResponse(status_code=422, content={"detail": str(exc)})


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


for router in (vision.router, copy.router, images.router, measurements.router, jobs.router):
    app.include_router(router, prefix=settings.api_prefix)
