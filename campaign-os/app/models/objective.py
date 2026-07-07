from enum import StrEnum

from app.models.common import DomainModel


class ObjectiveType(StrEnum):
    AWARENESS = "awareness"
    ACQUISITION = "acquisition"
    ACTIVATION = "activation"
    RETENTION = "retention"
    REVENUE = "revenue"


class CampaignObjective(DomainModel):
    type: ObjectiveType
    name: str
    description: str | None = None
    target_metric: str | None = None
