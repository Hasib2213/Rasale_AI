import base64
from dataclasses import dataclass

from fastapi import UploadFile

from app.core.errors import InvalidImageError


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


@dataclass(slots=True)
class ImagePayload:
    filename: str
    content_type: str
    data: bytes

    def anthropic_block(self) -> dict:
        return {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": self.content_type,
                "data": base64.b64encode(self.data).decode("ascii"),
            },
        }


async def read_image(file: UploadFile, max_bytes: int) -> ImagePayload:
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise InvalidImageError(
            f"Unsupported image type '{content_type}'. Use JPEG, PNG, GIF, or WebP."
        )

    data = await file.read(max_bytes + 1)
    if not data:
        raise InvalidImageError(f"Image '{file.filename}' is empty.")
    if len(data) > max_bytes:
        raise InvalidImageError(
            f"Image '{file.filename}' exceeds the {max_bytes}-byte limit."
        )

    return ImagePayload(
        filename=file.filename or "image",
        content_type=content_type,
        data=data,
    )


async def read_images(files: list[UploadFile], max_bytes: int) -> list[ImagePayload]:
    if not files:
        raise InvalidImageError("At least one image is required.")
    return [await read_image(file, max_bytes) for file in files]
