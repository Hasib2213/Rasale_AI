import json

from anthropic import AsyncAnthropic

from app.core.config import Settings
from app.core.errors import ProviderNotConfiguredError, ProviderResponseError
from app.prompts.system_prompts import COPY_SYSTEM_PROMPT, VISION_SYSTEM_PROMPT
from app.schemas.copy import CopyGenerateRequest, CopyGenerateResult
from app.schemas.vision import ProductVisionResult, TaxonomyCandidate
from app.utils.images import ImagePayload


class AnthropicProvider:
    def __init__(self, settings: Settings):
        if not settings.anthropic_api_key:
            raise ProviderNotConfiguredError("ANTHROPIC_API_KEY is not configured.")
        self.settings = settings
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key,
            timeout=settings.ai_request_timeout_seconds,
            max_retries=2,
        )

    async def close(self) -> None:
        await self.client.close()

    async def analyze_product(
        self,
        images: list[ImagePayload],
        taxonomy_candidates: list[TaxonomyCandidate],
    ) -> ProductVisionResult:
        user_text = (
            "Analyze the garment in the supplied images. Return only schema-valid data.\n\n"
            "Taxonomy candidates:\n"
            + json.dumps(
                [candidate.model_dump(mode="json") for candidate in taxonomy_candidates],
                ensure_ascii=False,
            )
        )
        content = [image.anthropic_block() for image in images]
        content.append({"type": "text", "text": user_text})

        response = await self.client.messages.create(
            model=self.settings.anthropic_vision_model,
            max_tokens=2500,
            system=VISION_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": content}],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": ProductVisionResult.model_json_schema(),
                }
            },
        )
        return ProductVisionResult.model_validate_json(self._text(response))

    async def generate_copy(self, request: CopyGenerateRequest) -> CopyGenerateResult:
        prompt = (
            "Create native product copy for exactly these language codes: "
            f"{', '.join(request.languages)}. Return one entry per requested language and no others.\n\n"
            "Verified product data:\n"
            + request.source.model_dump_json(indent=2)
        )
        response = await self.client.messages.create(
            model=self.settings.anthropic_copy_model,
            max_tokens=3000,
            system=COPY_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": CopyGenerateResult.model_json_schema(),
                }
            },
        )
        result = CopyGenerateResult.model_validate_json(self._text(response))

        expected = set(request.languages)
        returned = {item.language for item in result.copies}
        if returned != expected:
            raise ProviderResponseError(
                f"Copy language mismatch. Expected {sorted(expected)}, got {sorted(returned)}."
            )
        return result

    @staticmethod
    def _text(response: object) -> str:
        for block in getattr(response, "content", []):
            if getattr(block, "type", None) == "text":
                return block.text
        raise ProviderResponseError("Anthropic returned no text block.")
