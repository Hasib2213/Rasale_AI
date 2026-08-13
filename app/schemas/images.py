from typing import Literal

from pydantic import BaseModel, Field


HTMLImageModel = Literal[
    "fal-ai/flux-2/pro",
    "fal-ai/bytedance/seedream-5-lite",
    "fal-ai/nano-banana-2",
    "bg",
]


class GeneratedImage(BaseModel):
    url: str
    content_type: str | None = None
    width: int | None = None
    height: int | None = None


class ImageGenerationResult(BaseModel):
    shot_name: str
    ui_model: str
    provider_endpoint: str
    images: list[GeneratedImage]
    description: str | None = None


class ImageGenerationOptions(BaseModel):
    shot_name: str
    model: HTMLImageModel
    prompt: str = Field(min_length=5, max_length=4000)
    image_size: str = "portrait_4_3"
    output_format: Literal["jpeg", "png", "webp"] = "webp"
