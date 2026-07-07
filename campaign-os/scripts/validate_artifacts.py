import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.utils.frontmatter import collect_validation_errors


def main() -> int:
    artifact_paths = sorted(ROOT.joinpath("artifacts").rglob("*.md"))
    errors = collect_validation_errors(artifact_paths)

    if errors:
        print(
            json.dumps(
                [
                    error.model_copy(update={"artifact_path": path.relative_to(ROOT).as_posix()}).model_dump(
                        mode="json"
                    )
                    for path, error in errors.items()
                ],
                indent=2,
            )
        )
        return 1

    print(f"Validated {len(artifact_paths)} artifact markdown files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
