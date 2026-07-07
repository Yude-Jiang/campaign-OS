from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.schemas.artifact import (
    ArtifactDocument,
    ArtifactFrontMatter,
    ArtifactValidationFailure,
    ArtifactValidationIssue,
)

FRONT_MATTER_DELIMITER = "---"


class FrontMatterError(ValueError):
    pass


class ArtifactValidationError(ValueError):
    def __init__(self, failure: ArtifactValidationFailure) -> None:
        super().__init__("Artifact validation failed")
        self.failure = failure
        self.issues = failure.issues


def _issue(
    path: list[str | int],
    code: str,
    message: str,
    input_value: Any | None = None,
) -> ArtifactValidationIssue:
    return ArtifactValidationIssue(path=path, code=code, message=message, input=input_value)


def parse_markdown_front_matter(markdown: str) -> tuple[dict[str, Any], str]:
    normalized = markdown.lstrip("\ufeff")
    lines = normalized.splitlines()

    if not lines or lines[0].strip() != FRONT_MATTER_DELIMITER:
        raise FrontMatterError("Markdown artifact must start with YAML front matter")

    closing_index = next(
        (
            index
            for index, line in enumerate(lines[1:], start=1)
            if line.strip() == FRONT_MATTER_DELIMITER
        ),
        None,
    )
    if closing_index is None:
        raise FrontMatterError("YAML front matter closing delimiter is missing")

    raw_front_matter = "\n".join(lines[1:closing_index])
    body = "\n".join(lines[closing_index + 1 :]).strip()

    if not raw_front_matter.strip():
        raise FrontMatterError("YAML front matter must not be empty")

    try:
        loaded = yaml.safe_load(raw_front_matter)
    except yaml.YAMLError as exc:
        raise FrontMatterError(f"YAML front matter is invalid: {exc}") from exc

    if not isinstance(loaded, dict):
        raise FrontMatterError("YAML front matter must be a mapping")

    return loaded, body


def _validation_failure(
    issues: list[ArtifactValidationIssue],
    artifact_path: str | None = None,
) -> ArtifactValidationError:
    return ArtifactValidationError(
        ArtifactValidationFailure(artifact_path=artifact_path, issues=issues)
    )


def _pydantic_issues(error: ValidationError) -> list[ArtifactValidationIssue]:
    return [
        _issue(
            path=[str(part) if not isinstance(part, int) else part for part in item["loc"]],
            code=str(item["type"]),
            message=str(item["msg"]),
            input_value=item.get("input"),
        )
        for item in error.errors()
    ]


def validate_artifact_markdown(
    markdown: str,
    artifact_path: str | None = None,
) -> ArtifactDocument:
    try:
        front_matter, body = parse_markdown_front_matter(markdown)
        return ArtifactDocument(
            front_matter=ArtifactFrontMatter.model_validate(front_matter),
            body=body,
        )
    except FrontMatterError as exc:
        raise _validation_failure(
            [_issue(["front_matter"], "front_matter_error", str(exc))],
            artifact_path=artifact_path,
        ) from exc
    except ValidationError as exc:
        raise _validation_failure(_pydantic_issues(exc), artifact_path=artifact_path) from exc


def validate_artifact_file(path: str | Path) -> ArtifactDocument:
    artifact_path = Path(path)
    return validate_artifact_markdown(
        artifact_path.read_text(encoding="utf-8"),
        artifact_path.as_posix(),
    )


def collect_validation_errors(paths: list[Path]) -> dict[Path, ArtifactValidationFailure]:
    errors: dict[Path, ArtifactValidationFailure] = {}
    for path in paths:
        try:
            validate_artifact_file(path)
        except ArtifactValidationError as exc:
            errors[path] = exc.failure
    return errors
