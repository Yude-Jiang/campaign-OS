from app.schemas.artifact import ArtifactDocument, ArtifactStage, ArtifactStatus
from app.services import GateValidator, OrchestratorService, StageTransitionService
from app.utils.frontmatter import validate_artifact_markdown


def artifact_markdown(
    *,
    campaign_id: str = "campaign-1",
    stage: str = "S0",
    artifact_type: str = "charter",
    status: str = "approved",
    source_of_truth: str = "evidence/s0-charter.md",
) -> ArtifactDocument:
    return validate_artifact_markdown(
        f"""---
campaign_id: {campaign_id}
stage: {stage}
artifact_type: {artifact_type}
version: 1.0.0
status: {status}
owner: growth
source_of_truth: {source_of_truth}
last_updated: 2026-07-04
---
# Artifact

Artifact body.
"""
    )


def test_stage_transition_service_allows_s0_to_s9_adjacent_steps() -> None:
    service = StageTransitionService()
    stages = service.stage_sequence

    for index, stage in enumerate(stages[:-1]):
        assert service.validate_transition(stage, stages[index + 1]) == []


def test_stage_transition_service_rejects_skip_backward_and_same_stage() -> None:
    service = StageTransitionService()

    assert (
        service.validate_transition(ArtifactStage.S0, ArtifactStage.S2)[0].code
        == "invalid_transition"
    )
    assert (
        service.validate_transition(ArtifactStage.S2, ArtifactStage.S1)[0].code
        == "invalid_transition"
    )
    assert (
        service.validate_transition(ArtifactStage.S2, ArtifactStage.S2)[0].code
        == "invalid_transition"
    )


def test_gate_validator_returns_missing_required_artifacts() -> None:
    validator = GateValidator()

    missing, rejections = validator.validate(
        campaign_id="campaign-1",
        to_stage=ArtifactStage.S1,
        artifacts=[],
        evidence_registry=set(),
    )

    assert rejections == []
    assert missing[0].stage == ArtifactStage.S0
    assert missing[0].artifact_type == "charter"


def test_gate_validator_rejects_ineligible_status() -> None:
    artifact = artifact_markdown(status="draft")
    validator = GateValidator()

    missing, rejections = validator.validate(
        campaign_id="campaign-1",
        to_stage=ArtifactStage.S1,
        artifacts=[artifact],
        evidence_registry={"evidence/s0-charter.md"},
    )

    assert missing == []
    assert rejections[0].code == "ineligible_status"
    assert rejections[0].field == "status"


def test_gate_validator_rejects_external_source_of_truth() -> None:
    artifact = artifact_markdown(source_of_truth="external/s0-charter.md")
    validator = GateValidator()

    missing, rejections = validator.validate(
        campaign_id="campaign-1",
        to_stage=ArtifactStage.S1,
        artifacts=[artifact],
        evidence_registry={"evidence/s0-charter.md"},
    )

    assert missing == []
    assert rejections[0].code == "external_source_of_truth"
    assert rejections[0].field == "source_of_truth"


def test_orchestrator_allows_transition_when_gates_pass() -> None:
    artifact = artifact_markdown()
    service = OrchestratorService()

    result = service.evaluate_transition(
        campaign_id="campaign-1",
        from_stage=ArtifactStage.S0,
        to_stage=ArtifactStage.S1,
        artifacts=[artifact],
        evidence_registry={"evidence/s0-charter.md"},
    )

    assert result.allowed is True
    assert result.missing_artifacts == []
    assert result.rejection_reasons == []


def test_orchestrator_returns_missing_and_rejection_reasons_without_fixing_artifacts() -> None:
    artifact = artifact_markdown(status="draft", source_of_truth="external/s0-charter.md")
    service = OrchestratorService()

    result = service.evaluate_transition(
        campaign_id="campaign-1",
        from_stage=ArtifactStage.S0,
        to_stage=ArtifactStage.S2,
        artifacts=[artifact],
        evidence_registry={"evidence/s0-charter.md"},
    )

    assert result.allowed is False
    assert result.missing_artifacts
    assert {reason.code for reason in result.rejection_reasons} == {
        "invalid_transition",
        "external_source_of_truth",
    }
    assert artifact.front_matter.status == ArtifactStatus.DRAFT
    assert artifact.front_matter.source_of_truth == "external/s0-charter.md"
