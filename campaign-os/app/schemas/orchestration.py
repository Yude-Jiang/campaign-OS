from app.schemas.artifact import ArtifactStage, ArtifactType
from app.schemas.base import Schema


class RequiredArtifact(Schema):
    stage: ArtifactStage
    artifact_type: ArtifactType


class GateRejection(Schema):
    code: str
    message: str
    stage: ArtifactStage | None = None
    artifact_type: ArtifactType | None = None
    artifact_path: str | None = None
    field: str | None = None


class TransitionResult(Schema):
    allowed: bool
    from_stage: ArtifactStage
    to_stage: ArtifactStage
    missing_artifacts: list[RequiredArtifact]
    rejection_reasons: list[GateRejection]
