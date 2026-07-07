from pydantic import Field

from app.models.common import TimestampedEntity


class AudienceSegment(TimestampedEntity):
    name: str = ""
    description: str | None = None
    attributes: dict[str, str] = Field(default_factory=dict)
