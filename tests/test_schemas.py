from app.core.config import Settings
from app.schemas.copy import CopyGenerateRequest
from app.schemas.images import ImageGenerationOptions


def test_copy_request() -> None:
    payload = CopyGenerateRequest.model_validate(
        {
            "languages": ["pl", "en"],
            "source": {
                "brand": "Zara",
                "size": "M",
                "defects": ["Small mark at hem"],
            },
        }
    )
    assert payload.source.brand == "Zara"


def test_html_model_is_accepted() -> None:
    options = ImageGenerationOptions(
        shot_name="front_on_model",
        model="fal-ai/flux-2/pro",
        prompt="Model wearing the exact garment in a clean studio.",
    )
    assert options.model == "fal-ai/flux-2/pro"


def test_settings_accept_comma_separated_cors_origins() -> None:
    settings = Settings(cors_origins="http://localhost:3000, http://127.0.0.1:5500")

    assert settings.cors_origins == ["http://localhost:3000", "http://127.0.0.1:5500"]
