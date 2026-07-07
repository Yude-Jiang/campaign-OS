from enum import StrEnum

from app.models.common import DomainModel


class CreativeFormat(StrEnum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    HTML = "html"


class CreativeAsset(DomainModel):
    name: str
    format: CreativeFormat
    uri: str | None = None
    metadata: dict[str, str] | None = None
