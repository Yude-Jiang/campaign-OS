from typing import Literal, TypedDict

StatusFamily = Literal[
    "campaign",
    "stage",
    "artifact",
    "decision",
    "evidence",
    "task_priority",
    "task",
    "recheck_change",
]

StatusTone = Literal[
    "neutral",
    "info",
    "success",
    "warning",
    "danger",
    "frozen",
]


class StatusMeta(TypedDict):
    value: str
    label: str
    tone: StatusTone
    icon: str
    family: str
    known: bool


class StatusDefinition(TypedDict):
    label: str
    tone: StatusTone
    icon: str


STATUS_DEFINITIONS: dict[StatusFamily, dict[str, StatusDefinition]] = {
    "campaign": {
        "draft": {"label": "草稿", "tone": "neutral", "icon": "dot"},
        "active": {"label": "进行中", "tone": "info", "icon": "play"},
        "blocked": {"label": "受阻", "tone": "danger", "icon": "alert"},
        "on_hold": {"label": "暂停", "tone": "warning", "icon": "pause"},
        "completed": {"label": "已完成", "tone": "success", "icon": "check"},
        "archived": {"label": "已归档", "tone": "neutral", "icon": "archive"},
    },
    "stage": {
        "not_started": {"label": "未开始", "tone": "neutral", "icon": "circle"},
        "in_progress": {"label": "推进中", "tone": "info", "icon": "play"},
        "blocked": {"label": "受阻", "tone": "danger", "icon": "alert"},
        "completed": {"label": "已完成", "tone": "success", "icon": "check"},
    },
    "artifact": {
        "draft": {"label": "草稿", "tone": "neutral", "icon": "dot"},
        "in_review": {"label": "评审中", "tone": "info", "icon": "review"},
        "approved": {"label": "已批准", "tone": "success", "icon": "check"},
        "frozen": {"label": "已冻结", "tone": "frozen", "icon": "lock"},
        "rejected": {"label": "已拒绝", "tone": "danger", "icon": "x"},
        "deprecated": {"label": "已废弃", "tone": "warning", "icon": "archive"},
    },
    "decision": {
        "pending": {"label": "待确认", "tone": "warning", "icon": "clock"},
        "confirmed": {"label": "已确认", "tone": "success", "icon": "check"},
        "overridden": {"label": "已覆盖", "tone": "warning", "icon": "replace"},
        "closed": {"label": "已关闭", "tone": "neutral", "icon": "archive"},
    },
    "evidence": {
        "active": {"label": "有效", "tone": "success", "icon": "check"},
        "pending_review": {"label": "待复核", "tone": "warning", "icon": "review"},
        "expired": {"label": "已过期", "tone": "danger", "icon": "alert"},
        "deprecated": {"label": "已废弃", "tone": "warning", "icon": "archive"},
    },
    "task_priority": {
        "high": {"label": "高", "tone": "danger", "icon": "arrow-up"},
        "medium": {"label": "中", "tone": "warning", "icon": "minus"},
        "low": {"label": "低", "tone": "neutral", "icon": "arrow-down"},
    },
    "task": {
        "not_started": {"label": "未开始", "tone": "neutral", "icon": "circle"},
        "in_progress": {"label": "处理中", "tone": "info", "icon": "play"},
        "blocked": {"label": "受阻", "tone": "danger", "icon": "alert"},
        "done": {"label": "已完成", "tone": "success", "icon": "check"},
    },
    "recheck_change": {
        "improved": {"label": "改善", "tone": "success", "icon": "arrow-up"},
        "unchanged": {"label": "无变化", "tone": "neutral", "icon": "minus"},
        "declined": {"label": "下降", "tone": "danger", "icon": "arrow-down"},
        "competitor_filled": {"label": "竞品补位", "tone": "warning", "icon": "replace"},
        "we_filled": {"label": "我方补位", "tone": "success", "icon": "check"},
    },
}

UNKNOWN_STATUS: StatusDefinition = {
    "label": "Unknown",
    "tone": "neutral",
    "icon": "question",
}


def status_meta(family: str, value: str | None) -> StatusMeta:
    normalized_value = value or "unknown"
    family_definitions = STATUS_DEFINITIONS.get(family) if family in STATUS_DEFINITIONS else None
    definition = family_definitions.get(normalized_value) if family_definitions else None
    known = definition is not None
    resolved = definition or UNKNOWN_STATUS

    return {
        "value": normalized_value,
        "label": resolved["label"],
        "tone": resolved["tone"],
        "icon": resolved["icon"],
        "family": family,
        "known": known,
    }
