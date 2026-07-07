from enum import StrEnum

from app.models.common import DomainModel


class ChannelType(StrEnum):
    EMAIL = "email"
    PAID_SOCIAL = "paid_social"
    SEARCH = "search"
    DISPLAY = "display"
    SMS = "sms"
    PUSH = "push"
    DIRECT_MAIL = "direct_mail"


class Channel(DomainModel):
    type: ChannelType
    name: str
    external_id: str | None = None
