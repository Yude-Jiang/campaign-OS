from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class LifecycleStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


class DomainModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class EntityId(DomainModel):
    value: UUID = Field(default_factory=uuid4)

    def __str__(self) -> str:
        return str(self.value)


class TimestampedEntity(DomainModel):
    id: EntityId = Field(default_factory=EntityId)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
