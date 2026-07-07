from pydantic import Field

from app.schemas.base import Schema, TimestampedRead


class AudienceSegmentBase(Schema):
    name: str
    description: str | None = None
    attributes: dict[str, str] = Field(default_factory=dict)


class AudienceSegmentCreate(AudienceSegmentBase):
    pass


class AudienceSegmentRead(AudienceSegmentBase, TimestampedRead):
    pass
