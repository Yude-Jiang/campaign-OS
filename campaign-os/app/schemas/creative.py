from app.models.creative import CreativeFormat
from app.schemas.base import Schema


class CreativeAssetBase(Schema):
    name: str
    format: CreativeFormat
    uri: str | None = None
    metadata: dict[str, str] | None = None


class CreativeAssetCreate(CreativeAssetBase):
    pass


class CreativeAssetRead(CreativeAssetBase):
    pass
