from datetime import date

from pydantic import Field

from app.models.common import LifecycleStatus
from app.schemas.audience import AudienceSegmentCreate, AudienceSegmentRead
from app.schemas.base import Schema, TimestampedRead
from app.schemas.channel import ChannelCreate, ChannelRead
from app.schemas.creative import CreativeAssetCreate, CreativeAssetRead
from app.schemas.objective import CampaignObjectiveCreate, CampaignObjectiveRead


class CampaignBase(Schema):
    name: str
    objective: CampaignObjectiveCreate | None = None
    status: LifecycleStatus = LifecycleStatus.DRAFT
    starts_on: date | None = None
    ends_on: date | None = None
    audience_segments: list[AudienceSegmentCreate] = Field(default_factory=list)
    channels: list[ChannelCreate] = Field(default_factory=list)
    creative_assets: list[CreativeAssetCreate] = Field(default_factory=list)


class CampaignCreate(CampaignBase):
    pass


class CampaignRead(TimestampedRead):
    name: str
    objective: CampaignObjectiveRead | None = None
    status: LifecycleStatus
    starts_on: date | None = None
    ends_on: date | None = None
    audience_segments: list[AudienceSegmentRead] = Field(default_factory=list)
    channels: list[ChannelRead] = Field(default_factory=list)
    creative_assets: list[CreativeAssetRead] = Field(default_factory=list)
