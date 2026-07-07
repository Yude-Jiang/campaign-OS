from app.models.channel import ChannelType
from app.schemas.base import Schema


class ChannelBase(Schema):
    type: ChannelType
    name: str
    external_id: str | None = None


class ChannelCreate(ChannelBase):
    pass


class ChannelRead(ChannelBase):
    pass
