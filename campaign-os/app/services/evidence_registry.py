import csv
import sqlite3
from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Protocol

from app.schemas.evidence import (
    ClaimReferenceIssue,
    ClaimReferenceValidationResult,
    EvidenceClaim,
)

EVIDENCE_CSV_FIELDS: tuple[str, ...] = (
    "claim_id",
    "campaign_id",
    "business_line",
    "claim_text",
    "source_url",
    "source_level",
    "claim_scope",
    "externally_usable",
    "expiry_date",
    "status",
)


class EvidenceClaimStore(Protocol):
    def upsert(self, claim: EvidenceClaim) -> None:
        raise NotImplementedError

    def get(self, claim_id: str) -> EvidenceClaim | None:
        raise NotImplementedError

    def list_all(self) -> list[EvidenceClaim]:
        raise NotImplementedError


class InMemoryEvidenceClaimStore:
    def __init__(self) -> None:
        self._claims: dict[str, EvidenceClaim] = {}

    def upsert(self, claim: EvidenceClaim) -> None:
        self._claims[claim.claim_id] = claim

    def get(self, claim_id: str) -> EvidenceClaim | None:
        return self._claims.get(claim_id)

    def list_all(self) -> list[EvidenceClaim]:
        return list(self._claims.values())


class SQLiteEvidenceClaimStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self._initialize()

    def upsert(self, claim: EvidenceClaim) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO evidence_claims (
                    claim_id,
                    campaign_id,
                    business_line,
                    claim_text,
                    source_url,
                    source_level,
                    claim_scope,
                    externally_usable,
                    expiry_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(claim_id) DO UPDATE SET
                    campaign_id = excluded.campaign_id,
                    business_line = excluded.business_line,
                    claim_text = excluded.claim_text,
                    source_url = excluded.source_url,
                    source_level = excluded.source_level,
                    claim_scope = excluded.claim_scope,
                    externally_usable = excluded.externally_usable,
                    expiry_date = excluded.expiry_date,
                    status = excluded.status
                """,
                self._to_row(claim),
            )

    def get(self, claim_id: str) -> EvidenceClaim | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM evidence_claims WHERE claim_id = ?",
                (claim_id,),
            ).fetchone()

        if row is None:
            return None

        return self._from_row(row)

    def list_all(self) -> list[EvidenceClaim]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM evidence_claims ORDER BY claim_id"
            ).fetchall()

        return [self._from_row(row) for row in rows]

    def _initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS evidence_claims (
                    claim_id TEXT PRIMARY KEY,
                    campaign_id TEXT NOT NULL,
                    business_line TEXT NOT NULL,
                    claim_text TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    source_level TEXT NOT NULL,
                    claim_scope TEXT NOT NULL,
                    externally_usable INTEGER NOT NULL,
                    expiry_date TEXT NOT NULL,
                    status TEXT NOT NULL
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _to_row(
        self,
        claim: EvidenceClaim,
    ) -> tuple[str, str, str, str, str, str, str, int, str, str]:
        return (
            claim.claim_id,
            claim.campaign_id,
            claim.business_line,
            claim.claim_text,
            str(claim.source_url),
            claim.source_level.value,
            claim.claim_scope.value,
            int(claim.externally_usable),
            claim.expiry_date.isoformat(),
            claim.status.value,
        )

    def _from_row(self, row: sqlite3.Row) -> EvidenceClaim:
        return EvidenceClaim.model_validate(
            {
                "claim_id": row["claim_id"],
                "campaign_id": row["campaign_id"],
                "business_line": row["business_line"],
                "claim_text": row["claim_text"],
                "source_url": row["source_url"],
                "source_level": row["source_level"],
                "claim_scope": row["claim_scope"],
                "externally_usable": bool(row["externally_usable"]),
                "expiry_date": row["expiry_date"],
                "status": row["status"],
            }
        )


class EvidenceRegistry:
    def __init__(self, store: EvidenceClaimStore | None = None) -> None:
        self.store = store or InMemoryEvidenceClaimStore()

    def register_claim(self, claim: EvidenceClaim) -> EvidenceClaim:
        self.store.upsert(claim)
        return claim

    def get_claim(self, claim_id: str) -> EvidenceClaim | None:
        return self.store.get(claim_id)

    def import_csv(self, path: str | Path) -> list[EvidenceClaim]:
        with Path(path).open(newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            self._validate_csv_fields(reader.fieldnames)
            claims = [EvidenceClaim.model_validate(row) for row in reader]

        for claim in claims:
            self.register_claim(claim)

        return claims

    def export_csv(self, path: str | Path) -> None:
        claims = self.store.list_all()
        with Path(path).open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=EVIDENCE_CSV_FIELDS)
            writer.writeheader()
            for claim in claims:
                writer.writerow(self._to_csv_row(claim))

    def validate_claim_references(
        self,
        claim_ids: Sequence[str],
        as_of: date | None = None,
    ) -> ClaimReferenceValidationResult:
        reference_date = as_of or datetime.now(UTC).date()
        issues: list[ClaimReferenceIssue] = []

        for claim_id in claim_ids:
            claim = self.store.get(claim_id)
            if claim is None:
                issues.append(
                    ClaimReferenceIssue(
                        claim_id=claim_id,
                        code="unregistered_claim",
                        message=f"Claim {claim_id} must be registered before it can be referenced.",
                    )
                )
                continue

            if claim.expiry_date < reference_date:
                issues.append(
                    ClaimReferenceIssue(
                        claim_id=claim_id,
                        code="expired_claim",
                        message=f"Claim {claim_id} expired on {claim.expiry_date.isoformat()}.",
                    )
                )

        return ClaimReferenceValidationResult(valid=not issues, issues=issues)

    def _validate_csv_fields(self, fieldnames: Iterable[str] | None) -> None:
        fields = set(fieldnames or ())
        missing_fields = [field for field in EVIDENCE_CSV_FIELDS if field not in fields]
        if missing_fields:
            joined_fields = ", ".join(missing_fields)
            raise ValueError(f"Evidence CSV missing required fields: {joined_fields}")

    def _to_csv_row(self, claim: EvidenceClaim) -> dict[str, str]:
        return {
            "claim_id": claim.claim_id,
            "campaign_id": claim.campaign_id,
            "business_line": claim.business_line,
            "claim_text": claim.claim_text,
            "source_url": str(claim.source_url),
            "source_level": claim.source_level.value,
            "claim_scope": claim.claim_scope.value,
            "externally_usable": str(claim.externally_usable).lower(),
            "expiry_date": claim.expiry_date.isoformat(),
            "status": claim.status.value,
        }
