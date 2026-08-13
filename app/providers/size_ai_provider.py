import httpx

from app.core.config import Settings
from app.core.errors import ProviderNotConfiguredError
from app.schemas.measurements import MeasurementResult
from app.utils.images import ImagePayload


class SizeAIProvider:
    """
    Adapter for the local Size AI service named in the HTML.

    The HTML defines only base URL, API key, and station ID; it does not define the
    provider's actual endpoint or payload. This starter assumes POST /measure with
    multipart field name `images` and the response shape MeasurementResult.
    Change this one class when the real Size AI API contract is available.
    """

    def __init__(self, settings: Settings):
        if not settings.size_ai_base_url:
            raise ProviderNotConfiguredError(
                "SIZE_AI_BASE_URL is not configured. Manual measurements remain available."
            )
        self.settings = settings

    async def measure(
        self,
        images: list[ImagePayload],
        category: str | None,
    ) -> MeasurementResult:
        headers: dict[str, str] = {}
        if self.settings.size_ai_api_key:
            headers["x-api-key"] = self.settings.size_ai_api_key

        files = [
            ("images", (image.filename, image.data, image.content_type))
            for image in images
        ]
        data = {
            "station_id": self.settings.size_ai_station_id,
            "category": category or "",
        }

        async with httpx.AsyncClient(timeout=self.settings.ai_request_timeout_seconds) as client:
            response = await client.post(
                f"{self.settings.size_ai_base_url.rstrip('/')}/measure",
                headers=headers,
                files=files,
                data=data,
            )
            response.raise_for_status()
            return MeasurementResult.model_validate(response.json())
