import asyncio
import os
from typing import Any

import fal_client

from app.core.config import Settings
from app.core.errors import ProviderNotConfiguredError, ProviderResponseError
from app.schemas.images import GeneratedImage, ImageGenerationOptions, ImageGenerationResult
from app.utils.images import ImagePayload


# The HTML uses display/config IDs. These are translated to current image-edit endpoints.
MODEL_ENDPOINTS = {
    "fal-ai/flux-2/pro": "fal-ai/flux-2-pro/edit",
    "fal-ai/bytedance/seedream-5-lite": "fal-ai/bytedance/seedream/v5/lite/edit",
    "fal-ai/nano-banana-2": "fal-ai/nano-banana-2/edit",
    "bg": "fal-ai/imageutils/rembg",
}

SIZE_TO_ASPECT = {
    "portrait_4_3": "3:4",
    "portrait_16_9": "9:16",
    "square_hd": "1:1",
    "square": "1:1",
    "landscape_4_3": "4:3",
    "landscape_16_9": "16:9",
}


class FalProvider:
    def __init__(self, settings: Settings):
        if not settings.fal_key:
            raise ProviderNotConfiguredError("FAL_KEY is not configured.")
        self.settings = settings
        os.environ["FAL_KEY"] = settings.fal_key

    async def generate_from_source(
        self,
        image: ImagePayload,
        options: ImageGenerationOptions,
    ) -> ImageGenerationResult:
        endpoint = MODEL_ENDPOINTS[options.model]
        source_url = await asyncio.to_thread(
            fal_client.upload,
            image.data,
            image.content_type,
            image.filename,
        )

        arguments = self._arguments(endpoint, source_url, options)
        result: dict[str, Any] = await asyncio.to_thread(
            fal_client.subscribe,
            endpoint,
            arguments=arguments,
            with_logs=True,
            client_timeout=self.settings.ai_request_timeout_seconds,
        )

        images = self._extract_images(endpoint, result)
        if not images:
            raise ProviderResponseError(f"fal.ai endpoint '{endpoint}' returned no image URL.")

        return ImageGenerationResult(
            shot_name=options.shot_name,
            ui_model=options.model,
            provider_endpoint=endpoint,
            images=images,
            description=result.get("description"),
        )

    @staticmethod
    def _arguments(
        endpoint: str,
        source_url: str,
        options: ImageGenerationOptions,
    ) -> dict[str, Any]:
        if endpoint == "fal-ai/imageutils/rembg":
            return {"image_url": source_url}

        if endpoint == "fal-ai/flux-2-pro/edit":
            return {
                "prompt": options.prompt,
                "image_urls": [source_url],
                "image_size": options.image_size,
                # FLUX.2 Pro edit currently accepts jpeg/png, not webp.
                "output_format": "png" if options.output_format == "png" else "jpeg",
                "enable_safety_checker": True,
            }

        if endpoint == "fal-ai/nano-banana-2/edit":
            return {
                "prompt": options.prompt,
                "image_urls": [source_url],
                "aspect_ratio": SIZE_TO_ASPECT.get(options.image_size, "auto"),
                "output_format": options.output_format,
                "resolution": "1K",
                "limit_generations": True,
            }

        # Seedream's defaults are used deliberately because its accepted size/format
        # options differ from the other providers.
        return {
            "prompt": options.prompt,
            "image_urls": [source_url],
        }

    @staticmethod
    def _extract_images(endpoint: str, result: dict[str, Any]) -> list[GeneratedImage]:
        if endpoint == "fal-ai/imageutils/rembg":
            item = result.get("image") or {}
            return [GeneratedImage.model_validate(item)] if item.get("url") else []

        output: list[GeneratedImage] = []
        for item in result.get("images") or []:
            if item.get("url"):
                output.append(GeneratedImage.model_validate(item))
        return output
