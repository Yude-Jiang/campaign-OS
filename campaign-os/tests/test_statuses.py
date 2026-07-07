from app.utils.statuses import STATUS_DEFINITIONS, status_meta


def test_status_definitions_cover_required_families() -> None:
    assert set(STATUS_DEFINITIONS) == {
        "campaign",
        "stage",
        "artifact",
        "decision",
        "evidence",
        "task_priority",
        "task",
        "recheck_change",
    }


def test_status_meta_returns_known_mapping() -> None:
    meta = status_meta("artifact", "approved")

    assert meta["label"] == "已批准"
    assert meta["tone"] == "success"
    assert meta["known"] is True


def test_status_meta_returns_neutral_unknown_fallback() -> None:
    meta = status_meta("campaign", "not_a_real_status")

    assert meta["label"] == "Unknown"
    assert meta["tone"] == "neutral"
    assert meta["known"] is False
