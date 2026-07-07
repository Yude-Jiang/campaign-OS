from app.models.objective import ObjectiveType
from app.schemas.base import Schema


class CampaignObjectiveBase(Schema):
    type: ObjectiveType
    name: str
    description: str | None = None
    target_metric: str | None = None


class CampaignObjectiveCreate(CampaignObjectiveBase):
    pass


class CampaignObjectiveRead(CampaignObjectiveBase):
    pass
