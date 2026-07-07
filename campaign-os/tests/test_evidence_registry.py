from datetime import date
from pathlib import Path

import pytest

from app.schemas.evidence import (
    ClaimScope,
    EvidenceClaim,
    EvidenceStatus,
    SourceLevel,
)
from app.services import EvidenceRegistry, SQLiteEvidenceClaimStore


def claim(
    claim_id: str = "claim-1",
    expiry_date: date = date(2027, 1, 1),
) -> EvidenceClaim:
    return EvidenceClaim(
        claim_id=claim_id,
        campaign_id="campaign-1",
        business_line="growth",
        claim_text="Retention improved by 10 percent.",
        source_url="https://example.com/source",
        source_level=SourceLevel.PRIMARY,
        claim_scope=ClaimScope.CAMPAIGN,
        externally_usable=True,
        expiry_date=expiry_date,
        status=EvidenceStatus.ACTIVE,
    )


def test_register_claim_enables_first_register_then_reference() -> None:
    registry = EvidenceRegistry()
    registry.register_claim(claim())

    result = registry.validate_claim_references(["claim-1"], as_of=date(2026, 7, 4))

    assert result.valid is True
    assert result.issues == []


def test_validate_claim_references_flags_unregistered_and_expired_claims() -> None:
    registry = EvidenceRegistry()
    registry.register_claim(claim(claim_id="expired-claim", expiry_date=date(2026, 1, 1)))

    result = registry.validate_claim_references(
        ["missing-claim", "expired-claim"],
        as_of=date(2026, 7, 4),
    )

    assert result.valid is False
    assert [issue.code for issue in result.issues] == [
        "unregistered_claim",
        "expired_claim",
    ]


def test_csv_import_export_round_trip(tmp_path: Path) -> None:
    registry = EvidenceRegistry()
    registry.register_claim(claim())
    csv_path = tmp_path / "evidence.csv"

    registry.export_csv(csv_path)

    imported_registry = EvidenceRegistry()
    imported_claims = imported_registry.import_csv(csv_path)

    assert len(imported_claims) == 1
    assert imported_registry.get_claim("claim-1") == claim()


def test_csv_import_requires_all_fields(tmp_path: Path) -> None:
    csv_path = tmp_path / "bad-evidence.csv"
    csv_path.write_text("claim_id,campaign_id\nclaim-1,campaign-1\n", encoding="utf-8")
    registry = EvidenceRegistry()

    with pytest.raises(ValueError, match="missing required fields"):
        registry.import_csv(csv_path)


def test_sqlite_store_persists_registered_claim(tmp_path: Path) -> None:
    database_path = tmp_path / "evidence.db"
    registry = EvidenceRegistry(SQLiteEvidenceClaimStore(database_path))
    registry.register_claim(claim())

    reloaded_registry = EvidenceRegistry(SQLiteEvidenceClaimStore(database_path))

    assert reloaded_registry.get_claim("claim-1") == claim()
