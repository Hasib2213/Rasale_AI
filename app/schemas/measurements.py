from pydantic import BaseModel, ConfigDict, Field


class Measurement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    label_pl: str
    label_en: str
    value_cm: float = Field(gt=0)
    confidence: float = Field(ge=0, le=1)


class MeasurementResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    measurements: list[Measurement]
    requires_review: bool
    review_reasons: list[str]
