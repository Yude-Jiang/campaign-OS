from collections.abc import Sequence

from app.schemas.artifact import ArtifactDocument, ArtifactStage
from app.schemas.orchestration import TransitionResult
from app.services.gate_validator import GateValidator
from app.services.stage_transition import StageTransitionService


class OrchestratorService:
    def __init__(
        self,
        stage_transition_service: StageTransitionService | None = None,
        gate_validator: GateValidator | None = None,
    ) -> None:
        self.stage_transition_service = stage_transition_service or StageTransitionService()
        self.gate_validator = gate_validator or GateValidator()

    def evaluate_transition(
        self,
        campaign_id: str,
        from_stage: ArtifactStage,
        to_stage: ArtifactStage,
        artifacts: Sequence[ArtifactDocument],
        evidence_registry: set[str],
    ) -> TransitionResult:
        transition_rejections = self.stage_transition_service.validate_transition(
            from_stage=from_stage,
            to_stage=to_stage,
        )
        missing_artifacts, gate_rejections = self.gate_validator.validate(
            campaign_id=campaign_id,
            to_stage=to_stage,
            artifacts=artifacts,
            evidence_registry=evidence_registry,
        )
        rejection_reasons = [*transition_rejections, *gate_rejections]

        return TransitionResult(
            allowed=not missing_artifacts and not rejection_reasons,
            from_stage=from_stage,
            to_stage=to_stage,
            missing_artifacts=missing_artifacts,
            rejection_reasons=rejection_reasons,
        )
