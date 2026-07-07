from collections.abc import Mapping, Sequence

from app.schemas.artifact import ArtifactDocument, ArtifactStage, ArtifactStatus, ArtifactType
from app.schemas.orchestration import GateRejection, RequiredArtifact

RequiredArtifactMap = Mapping[ArtifactStage, Sequence[RequiredArtifact]]


DEFAULT_REQUIRED_ARTIFACTS: dict[ArtifactStage, tuple[RequiredArtifact, ...]] = {
    ArtifactStage.S1: (
        RequiredArtifact(stage=ArtifactStage.S0, artifact_type=ArtifactType.CHARTER),
    ),
    ArtifactStage.S2: (
        RequiredArtifact(
            stage=ArtifactStage.S1,
            artifact_type=ArtifactType.PERSONA_VALUE_PROPOSITION,
        ),
    ),
    ArtifactStage.S3: (
        RequiredArtifact(
            stage=ArtifactStage.S2,
            artifact_type=ArtifactType.BENCHMARK_QUESTIONS,
        ),
    ),
}


class GateValidator:
    def __init__(
        self,
        required_artifacts: RequiredArtifactMap | None = None,
        eligible_statuses: set[ArtifactStatus] | None = None,
    ) -> None:
        self.required_artifacts = (
            required_artifacts if required_artifacts is not None else DEFAULT_REQUIRED_ARTIFACTS
        )
        self.eligible_statuses = (
            eligible_statuses if eligible_statuses is not None else {ArtifactStatus.APPROVED}
        )

    def validate(
        self,
        campaign_id: str,
        to_stage: ArtifactStage,
        artifacts: Sequence[ArtifactDocument],
        evidence_registry: set[str],
    ) -> tuple[list[RequiredArtifact], list[GateRejection]]:
        missing_artifacts = self._missing_artifacts(to_stage, artifacts)
        rejections = [
            *self._campaign_rejections(campaign_id, artifacts),
            *self._status_rejections(to_stage, artifacts),
            *self._evidence_rejections(artifacts, evidence_registry),
        ]

        return missing_artifacts, rejections

    def _missing_artifacts(
        self,
        to_stage: ArtifactStage,
        artifacts: Sequence[ArtifactDocument],
    ) -> list[RequiredArtifact]:
        missing: list[RequiredArtifact] = []
        for required in self.required_artifacts.get(to_stage, ()):
            if not any(self._matches_required(artifact, required) for artifact in artifacts):
                missing.append(required)
        return missing

    def _status_rejections(
        self,
        to_stage: ArtifactStage,
        artifacts: Sequence[ArtifactDocument],
    ) -> list[GateRejection]:
        rejections: list[GateRejection] = []
        for required in self.required_artifacts.get(to_stage, ()):
            for artifact in artifacts:
                if not self._matches_required(artifact, required):
                    continue
                if artifact.front_matter.status not in self.eligible_statuses:
                    rejections.append(
                        GateRejection(
                            code="ineligible_status",
                            message=(
                                f"Artifact {required.stage}/{required.artifact_type} has status "
                                f"{artifact.front_matter.status}; expected one of "
                                f"{sorted(status.value for status in self.eligible_statuses)}."
                            ),
                            stage=required.stage,
                            artifact_type=required.artifact_type,
                            artifact_path=artifact.front_matter.source_of_truth,
                            field="status",
                        )
                    )
        return rejections

    def _campaign_rejections(
        self,
        campaign_id: str,
        artifacts: Sequence[ArtifactDocument],
    ) -> list[GateRejection]:
        return [
            GateRejection(
                code="campaign_mismatch",
                message=(
                    f"Artifact belongs to campaign {artifact.front_matter.campaign_id}, "
                    f"not {campaign_id}."
                ),
                stage=artifact.front_matter.stage,
                artifact_type=artifact.front_matter.artifact_type,
                artifact_path=artifact.front_matter.source_of_truth,
                field="campaign_id",
            )
            for artifact in artifacts
            if artifact.front_matter.campaign_id != campaign_id
        ]

    def _evidence_rejections(
        self,
        artifacts: Sequence[ArtifactDocument],
        evidence_registry: set[str],
    ) -> list[GateRejection]:
        return [
            GateRejection(
                code="external_source_of_truth",
                message=(
                    f"Artifact source_of_truth {artifact.front_matter.source_of_truth} "
                    "is not registered evidence."
                ),
                stage=artifact.front_matter.stage,
                artifact_type=artifact.front_matter.artifact_type,
                artifact_path=artifact.front_matter.source_of_truth,
                field="source_of_truth",
            )
            for artifact in artifacts
            if artifact.front_matter.source_of_truth not in evidence_registry
        ]

    def _matches_required(
        self,
        artifact: ArtifactDocument,
        required: RequiredArtifact,
    ) -> bool:
        return (
            artifact.front_matter.stage == required.stage
            and artifact.front_matter.artifact_type == required.artifact_type
        )
