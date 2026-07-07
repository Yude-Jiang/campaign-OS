from typing import Any

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.utils.statuses import status_meta

templates = Jinja2Templates(directory="templates")
templates.env.globals["status_meta"] = status_meta
router = APIRouter()


def page_context(
    request: Request,
    *,
    template_name: str,
    active_nav: str,
    campaign_id: str | None = None,
    breadcrumbs: list[dict[str, str | None]] | None = None,
    **extra_context: Any,
) -> dict[str, Any]:
    return {
        "request": request,
        "template_name": template_name,
        "active_nav": active_nav,
        "campaign_id": campaign_id,
        "campaign_name": "Campaign placeholder" if campaign_id else "No campaign selected",
        "current_stage": "S0",
        "breadcrumbs": breadcrumbs or [],
        "global_alerts": [],
        **extra_context,
    }


@router.get("/")
def dashboard(request: Request, show_error: bool = False) -> Any:
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        page_context(
            request,
            template_name="dashboard.html",
            active_nav="dashboard",
            breadcrumbs=[{"label": "Dashboard", "href": None}],
            dashboard_statuses=[
                {"label": "Campaign", "family": "campaign", "value": "active"},
                {"label": "Gate", "family": "stage", "value": "blocked"},
                {"label": "Evidence", "family": "evidence", "value": "pending_review"},
            ],
            filters_bar={
                "title": "Workspace filters",
                "description": "Placeholder controls for future table and list parameters.",
                "search_placeholder": "Search campaigns",
                "filters": [
                    {
                        "label": "Status",
                        "name": "status",
                        "options": [
                            {"label": "Any status", "value": "", "selected": True},
                            {"label": "Active", "value": "active"},
                            {"label": "Blocked", "value": "blocked"},
                        ],
                    },
                    {
                        "label": "Stage",
                        "name": "stage",
                        "options": [
                            {"label": "Any stage", "value": "", "selected": True},
                            {"label": "S0", "value": "S0"},
                            {"label": "S1", "value": "S1"},
                        ],
                    },
                ],
                "actions": [{"label": "Reset", "href": "/", "class": "button--secondary"}],
            },
            dashboard_show_error=show_error,
            empty_state={
                "icon": "table",
                "title": "No campaigns yet",
                "message": "Campaign rows will appear here once a backend list source is connected.",
                "action_label": "New campaign",
                "action_href": "/campaigns/new",
            },
            error_state={
                "icon": "!",
                "title": "Campaign list unavailable",
                "message": "This placeholder shows how a table error state will render.",
                "retry_label": "Retry",
                "back_label": "Back to dashboard",
                "back_href": "/",
            },
            pagination={
                "current_page": 1,
                "total_pages": 1,
                "summary": "Showing 0 campaigns",
            },
        ),
    )


@router.get("/campaigns/new")
def campaign_new(request: Request) -> Any:
    return templates.TemplateResponse(
        request,
        "campaign_new.html",
        page_context(
            request,
            template_name="campaign_new.html",
            active_nav="overview",
            breadcrumbs=[
                {"label": "Dashboard", "href": "/"},
                {"label": "New Campaign", "href": None},
            ],
        ),
    )


@router.get("/campaigns/{campaign_id}")
def campaign_overview(request: Request, campaign_id: str) -> Any:
    return templates.TemplateResponse(
        request,
        "campaign_overview.html",
        campaign_page_context(
            request,
            campaign_id=campaign_id,
            template_name="campaign_overview.html",
            active_nav="overview",
            current_label="Overview",
            overview_statuses=[
                {"label": "Campaign", "family": "campaign", "value": "active"},
                {"label": "Artifact", "family": "artifact", "value": "approved"},
                {"label": "Decision", "family": "decision", "value": "pending"},
                {"label": "Fallback", "family": "campaign", "value": "unexpected_status"},
            ],
            global_alerts=[
                {
                    "tone": "info",
                    "icon": "i",
                    "title": "Overview shell",
                    "message": "Summary modules are placeholders until FE-10 data binding.",
                },
                {
                    "tone": "warning",
                    "icon": "!",
                    "title": "Gate context placeholder",
                    "message": "Gate rejection details will reuse this alert surface.",
                },
            ],
        ),
    )


@router.get("/campaigns/{campaign_id}/pipeline")
def pipeline(request: Request, campaign_id: str) -> Any:
    return templates.TemplateResponse(
        request,
        "pipeline.html",
        campaign_page_context(
            request,
            campaign_id=campaign_id,
            template_name="pipeline.html",
            active_nav="pipeline",
            current_label="Pipeline",
            stage_statuses=[
                {"stage": "S0", "family": "stage", "value": "completed"},
                {"stage": "S1", "family": "stage", "value": "completed"},
                {"stage": "S2", "family": "stage", "value": "in_progress"},
                {"stage": "S3", "family": "stage", "value": "blocked"},
                {"stage": "S4", "family": "stage", "value": "not_started"},
                {"stage": "S5", "family": "stage", "value": "not_started"},
                {"stage": "S6", "family": "stage", "value": "not_started"},
                {"stage": "S7", "family": "stage", "value": "not_started"},
                {"stage": "S8", "family": "stage", "value": "not_started"},
                {"stage": "S9", "family": "stage", "value": "not_started"},
            ],
            pipeline_alert={
                "tone": "warning",
                "icon": "!",
                "title": "Pipeline gate warning placeholder",
                "message": "Future gate validation output can render here without changing layout.",
            },
        ),
    )


@router.get("/campaigns/{campaign_id}/artifacts")
def artifacts_list(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(
        request,
        campaign_id,
        "artifacts_list.html",
        "artifacts",
        filters_bar={
            "title": "Artifact filters",
            "description": "Filter shell for artifact list pages.",
            "search_placeholder": "Search artifacts",
            "filters": [
                {
                    "label": "Status",
                    "name": "status",
                    "options": [
                        {"label": "Any status", "value": "", "selected": True},
                        {"label": "Approved", "value": "approved"},
                        {"label": "Rejected", "value": "rejected"},
                    ],
                },
            ],
        },
        empty_state={
            "icon": "doc",
            "title": "No artifacts",
            "message": "Artifact rows will appear here after backend data is connected.",
        },
        pagination={
            "current_page": 1,
            "total_pages": 1,
            "summary": "Showing 0 artifacts",
        },
    )


@router.get("/campaigns/{campaign_id}/artifacts/{artifact_id}")
def artifact_detail(request: Request, campaign_id: str, artifact_id: str) -> Any:
    return campaign_template_response(
        request,
        campaign_id,
        "artifact_detail.html",
        "artifacts",
        current_label="Artifact Detail",
        artifact_id=artifact_id,
    )


@router.get("/campaigns/{campaign_id}/decisions")
def decisions_list(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "decisions_list.html", "decisions")


@router.get("/campaigns/{campaign_id}/decisions/{decision_id}")
def decision_detail(request: Request, campaign_id: str, decision_id: str) -> Any:
    return campaign_template_response(
        request,
        campaign_id,
        "decision_detail.html",
        "decisions",
        current_label="Decision Detail",
        decision_id=decision_id,
    )


@router.get("/campaigns/{campaign_id}/evidence")
def evidence_registry(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "evidence_registry.html", "evidence")


@router.get("/campaigns/{campaign_id}/timeline")
def timeline(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "timeline.html", "timeline")


@router.get("/campaigns/{campaign_id}/distribution")
def distribution(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "distribution.html", "distribution")


@router.get("/campaigns/{campaign_id}/publish-log")
def publish_log(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "publish_log.html", "publish-log")


@router.get("/campaigns/{campaign_id}/recheck")
def recheck(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "recheck.html", "recheck")


@router.get("/campaigns/{campaign_id}/versions")
def versions(request: Request, campaign_id: str) -> Any:
    return campaign_template_response(request, campaign_id, "versions.html", "versions")


def campaign_template_response(
    request: Request,
    campaign_id: str,
    template_name: str,
    active_nav: str,
    current_label: str | None = None,
    **extra_context: Any,
) -> Any:
    return templates.TemplateResponse(
        request,
        template_name,
        campaign_page_context(
            request,
            campaign_id=campaign_id,
            template_name=template_name,
            active_nav=active_nav,
            current_label=current_label,
            **extra_context,
        ),
    )


def campaign_page_context(
    request: Request,
    *,
    campaign_id: str,
    template_name: str,
    active_nav: str,
    current_label: str | None = None,
    **extra_context: Any,
) -> dict[str, Any]:
    label = current_label or active_nav.replace("-", " ").replace("_", " ").title()
    return page_context(
        request,
        template_name=template_name,
        active_nav=active_nav,
        campaign_id=campaign_id,
        breadcrumbs=[
            {"label": "Dashboard", "href": "/"},
            {"label": "Campaign", "href": f"/campaigns/{campaign_id}"},
            {"label": label, "href": None},
        ],
        **extra_context,
    )
