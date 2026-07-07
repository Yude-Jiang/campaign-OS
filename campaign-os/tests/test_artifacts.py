from pathlib import Path

import pytest

from app.schemas.artifact import ArtifactStage, ArtifactStatus, ArtifactType
from app.utils.frontmatter import (
    ArtifactValidationError,
    validate_artifact_file,
    validate_artifact_markdown,
)

ROOT = Path(__file__).resolve().parents[1]


def test_markdown_front_matter_is_validated() -> None:
    document = validate_artifact_markdown(
        """---
id: sample-artifact
title: Sample Artifact
campaign_id: sample-campaign
stage: S0
artifact_type: charter
status: draft
version: 0.1.0
owner: growth
source_of_truth: docs/sample.md
last_updated: 2026-07-04
---
# Sample Artifact

Body text.
"""
    )

    assert document.front_matter.stage == ArtifactStage.S0
    assert document.front_matter.artifact_type == ArtifactType.CHARTER
    assert document.front_matter.status == ArtifactStatus.DRAFT
    assert document.body.startswith("# Sample Artifact")


def test_markdown_without_front_matter_fails() -> None:
    with pytest.raises(ArtifactValidationError) as exc_info:
        validate_artifact_markdown("# Missing front matter")

    failure = exc_info.value.failure
    assert failure.ok is False
    assert failure.issues[0].path == ["front_matter"]
    assert failure.issues[0].code == "front_matter_error"


def test_invalid_status_version_and_source_of_truth_return_structured_errors() -> None:
    with pytest.raises(ArtifactValidationError) as exc_info:
        validate_artifact_markdown(
            """---
campaign_id: sample-campaign
stage: S0
artifact_type: charter
status: done
version: v1
owner: growth
source_of_truth: ""
last_updated: 2026-07-04
---
# Sample Artifact
"""
        )

    fields = {issue.path[0] for issue in exc_info.value.issues}
    assert {"status", "version", "source_of_truth"} <= fields


def test_missing_required_fields_return_structured_errors() -> None:
    with pytest.raises(ArtifactValidationError) as exc_info:
        validate_artifact_markdown(
            """---
campaign_id: sample-campaign
stage: S0
version: 0.1.0
status: draft
source_of_truth: docs/sample.md
---
# Sample Artifact
"""
        )

    missing_fields = {
        issue.path[0] for issue in exc_info.value.issues if issue.code == "missing"
    }
    assert {"artifact_type", "owner", "last_updated"} <= missing_fields
    assert exc_info.value.failure.model_dump(mode="json") == {
        "ok": False,
        "artifact_path": None,
        "issues": [
            {
                "path": ["artifact_type"],
                "code": "missing",
                "message": "Field required",
                "input": {
                    "campaign_id": "sample-campaign",
                    "stage": "S0",
                    "version": "0.1.0",
                    "status": "draft",
                    "source_of_truth": "docs/sample.md",
                },
            },
            {
                "path": ["owner"],
                "code": "missing",
                "message": "Field required",
                "input": {
                    "campaign_id": "sample-campaign",
                    "stage": "S0",
                    "version": "0.1.0",
                    "status": "draft",
                    "source_of_truth": "docs/sample.md",
                },
            },
            {
                "path": ["last_updated"],
                "code": "missing",
                "message": "Field required",
                "input": {
                    "campaign_id": "sample-campaign",
                    "stage": "S0",
                    "version": "0.1.0",
                    "status": "draft",
                    "source_of_truth": "docs/sample.md",
                },
            },
        ],
    }


def test_empty_front_matter_does_not_silently_fallback() -> None:
    with pytest.raises(ArtifactValidationError) as exc_info:
        validate_artifact_markdown(
            """---
---
# Sample Artifact
"""
        )

    assert exc_info.value.issues[0].code == "front_matter_error"
    assert "must not be empty" in exc_info.value.issues[0].message


def test_example_artifacts_validate() -> None:
    paths = sorted(ROOT.joinpath("artifacts", "examples").glob("*.md"))

    assert paths
    for path in paths:
        validate_artifact_file(path)


def test_required_template_artifacts_exist_and_validate() -> None:
    template_names = [
        "S0-charter.md",
        "S1-persona-vp.md",
        "S2-benchmark-questions.md",
    ]

    for name in template_names:
        validate_artifact_file(ROOT.joinpath("artifacts", "templates", name))
