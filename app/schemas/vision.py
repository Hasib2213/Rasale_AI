from pydantic import BaseModel, ConfigDict, Field


class EvidenceField(BaseModel):
    model_config = ConfigDict(extra="forbid")

    value: str | None
    confidence: float = Field(ge=0, le=1)
    evidence_image_index: int | None = Field(default=None, ge=0)
    uncertain_reason: str | None = None


class ColorField(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None
    hex: str | None = Field(default=None, description="HEX colour such as #AABBCC")
    confidence: float = Field(ge=0, le=1)
    evidence_image_index: int | None = Field(default=None, ge=0)
    uncertain_reason: str | None = None


class CategorySelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str | None
    name: str | None
    confidence: float = Field(ge=0, le=1)
    uncertain_reason: str | None = None


class Defect(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str
    description: str
    confidence: float = Field(ge=0, le=1)
    evidence_image_index: int | None = Field(default=None, ge=0)


class TaxonomyAttribute(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    value: str
    confidence: float = Field(ge=0, le=1)


class ProductVisionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: CategorySelection
    brand: EvidenceField
    size: EvidenceField
    composition: EvidenceField
    fit: EvidenceField
    color: ColorField
    condition: EvidenceField
    care: EvidenceField
    defects: list[Defect]
    taxonomy_attributes: list[TaxonomyAttribute]
    requires_review: bool
    review_reasons: list[str]


class TaxonomyCandidate(BaseModel):
    id: str
    name: str
    allowed_attributes: dict[str, list[str]] = Field(default_factory=dict)
