from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AnyUrl, ConfigDict, Field, StringConstraints

from app.schemas.base import Schema

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class SourceLevel(StrEnum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    INTERNAL = "internal"
    UNKNOWN = "unknown"


class ClaimScope(StrEnum):
    CAMPAIGN = "campaign"
    BUSINESS_LINE = "business_line"
    GLOBAL = "global"


class EvidenceStatus(StrEnum):
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class EvidenceClaim(Schema):
    model_config = ConfigDict(from_attributes=True)

    claim_id: NonEmptyString
    campaign_id: NonEmptyString
    business_line: NonEmptyString
    claim_text: NonEmptyString
    source_url: AnyUrl
    source_level: SourceLevel
    claim_scope: ClaimScope
    externally_usable: bool
    expiry_date: date
    status: EvidenceStatus = EvidenceStatus.ACTIVE


class ClaimReferenceIssue(Schema):
    claim_id: str
    code: Literal["unregistered_claim", "expired_claim"]
    message: str


class ClaimReferenceValidationResult(Schema):
    valid: bool
    issues: list[ClaimReferenceIssue] = Field(default_factory=list)
