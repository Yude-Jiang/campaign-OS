from datetime import date

from pydantic import Field

from app.models.audience import AudienceSegment
from app.models.channel import Channel
from app.models.common import LifecycleStatus, TimestampedEntity
from app.models.creative import CreativeAsset
from app.models.objective import CampaignObjective


class Campaign(TimestampedEntity):
    name: str = ""
    objective: CampaignObjective | None = None
    status: LifecycleStatus = LifecycleStatus.DRAFT
    starts_on: date | None = None
    ends_on: date | None = None
    audience_segments: list[AudienceSegment] = Field(default_factory=list)
    channels: list[Channel] = Field(default_factory=list)
    creative_assets: list[CreativeAsset] = Field(default_factory=list)
