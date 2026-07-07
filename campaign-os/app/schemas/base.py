from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.common import EntityId


class Schema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampedRead(Schema):
    id: UUID
    created_at: datetime
    updated_at: datetime

    @field_validator("id", mode="before")
    @classmethod
    def unwrap_entity_id(cls, value: Any) -> Any:
        if isinstance(value, EntityId):
            return value.value
        return value
