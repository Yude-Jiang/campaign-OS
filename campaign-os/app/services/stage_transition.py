from app.schemas.artifact import ArtifactStage
from app.schemas.orchestration import GateRejection


class StageTransitionService:
    stage_sequence: tuple[ArtifactStage, ...] = (
        ArtifactStage.S0,
        ArtifactStage.S1,
        ArtifactStage.S2,
        ArtifactStage.S3,
        ArtifactStage.S4,
        ArtifactStage.S5,
        ArtifactStage.S6,
        ArtifactStage.S7,
        ArtifactStage.S8,
        ArtifactStage.S9,
    )

    def validate_transition(
        self,
        from_stage: ArtifactStage,
        to_stage: ArtifactStage,
    ) -> list[GateRejection]:
        if not self.is_forward_step(from_stage, to_stage):
            return [
                GateRejection(
                    code="invalid_transition",
                    message=(
                        f"Transition from {from_stage} to {to_stage} "
                        "is not an allowed next step."
                    ),
                    stage=to_stage,
                )
            ]

        return []

    def is_forward_step(
        self,
        from_stage: ArtifactStage,
        to_stage: ArtifactStage,
    ) -> bool:
        from_index = self.stage_sequence.index(from_stage)
        to_index = self.stage_sequence.index(to_stage)
        return to_index == from_index + 1
