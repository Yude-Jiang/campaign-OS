from datetime import date
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import Field, StringConstraints, field_validator

from app.schemas.base import Schema


class ArtifactStage(StrEnum):
    S0 = "S0"
    S1 = "S1"
    S2 = "S2"
    S3 = "S3"
    S4 = "S4"
    S5 = "S5"
    S6 = "S6"
    S7 = "S7"
    S8 = "S8"
    S9 = "S9"


class ArtifactStatus(StrEnum):
    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    DEPRECATED = "deprecated"


class ArtifactType(StrEnum):
    CHARTER = "charter"
    PERSONA_VALUE_PROPOSITION = "persona_value_proposition"
    BENCHMARK_QUESTIONS = "benchmark_questions"
    INTAKE = "intake"
    BRIEF = "brief"
    STRATEGY = "strategy"
    PLAN = "plan"
    LAUNCH = "launch"
    RETROSPECTIVE = "retrospective"


Semver = Annotated[str, StringConstraints(pattern=r"^\d+\.\d+\.\d+$")]
NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ArtifactFrontMatter(Schema):
    campaign_id: NonEmptyString
    stage: ArtifactStage
    artifact_type: ArtifactType
    version: Semver
    status: ArtifactStatus
    owner: NonEmptyString
    source_of_truth: NonEmptyString
    last_updated: date
    tags: list[NonEmptyString] = Field(default_factory=list)

    @field_validator("source_of_truth", mode="before")
    @classmethod
    def source_of_truth_must_be_scalar(cls, value: Any) -> Any:
        if isinstance(value, list | dict):
            raise ValueError("source_of_truth must be a single non-empty reference")
        return value


class ArtifactDocument(Schema):
    front_matter: ArtifactFrontMatter
    body: NonEmptyString


class ArtifactValidationIssue(Schema):
    path: list[str | int] = Field(default_factory=list)
    code: str
    message: str
    input: Any | None = None


class ArtifactValidationFailure(Schema):
    ok: Literal[False] = False
    artifact_path: str | None = None
    issues: list[ArtifactValidationIssue]
