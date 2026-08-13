from pydantic import BaseModel, ConfigDict, Field


class CopySourceData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    brand: str | None = None
    size: str | None = None
    composition: str | None = None
    fit: str | None = None
    color: str | None = None
    condition: str | None = None
    care: str | None = None
    defects: list[str] = Field(default_factory=list)
    category: str | None = None
    taxonomy_attributes: dict[str, str] = Field(default_factory=dict)


class CopyGenerateRequest(BaseModel):
    product_id: str | None = None
    languages: list[str] = Field(default_factory=lambda: ["pl", "en"], min_length=1)
    source: CopySourceData


class LanguageCopy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: str
    seo_title: str
    seo_description: str
    keywords: list[str]


class LocalizedCopy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language: str
    content: LanguageCopy


class CopyGenerateResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    copies: list[LocalizedCopy]
    requires_review: bool
    review_reasons: list[str]
