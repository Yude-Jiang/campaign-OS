from fastapi.testclient import TestClient


def test_dashboard_page_renders(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Campaign OS" in response.text
    assert "Dashboard" in response.text
    assert "status-chip" in response.text
    assert "进行中" in response.text
    assert "filters-bar" in response.text
    assert "No campaigns yet" in response.text
    assert "pagination" in response.text


def test_dashboard_error_state_can_render(client: TestClient) -> None:
    response = client.get("/?show_error=true")

    assert response.status_code == 200
    assert "state-card--error" in response.text
    assert "Campaign list unavailable" in response.text


def test_campaign_overview_page_renders(client: TestClient) -> None:
    response = client.get("/campaigns/demo-campaign")

    assert response.status_code == 200
    assert "Campaign Overview" in response.text
    assert "View pipeline" in response.text
    assert "Unknown" in response.text
    assert "status-chip--unknown" in response.text
    assert "alerts-panel__list" in response.text
    assert "Gate context placeholder" in response.text


def test_pipeline_page_renders(client: TestClient) -> None:
    response = client.get("/campaigns/demo-campaign/pipeline")

    assert response.status_code == 200
    assert "Pipeline" in response.text
    assert "S9" in response.text
    assert "status-chip--danger" in response.text
    assert "未开始" in response.text
    assert "alert-banner--warning" in response.text


def test_all_frontend_placeholder_routes_render(client: TestClient) -> None:
    routes = [
        "/campaigns/new",
        "/campaigns/demo-campaign/artifacts",
        "/campaigns/demo-campaign/artifacts/demo-artifact",
        "/campaigns/demo-campaign/decisions",
        "/campaigns/demo-campaign/decisions/demo-decision",
        "/campaigns/demo-campaign/evidence",
        "/campaigns/demo-campaign/timeline",
        "/campaigns/demo-campaign/distribution",
        "/campaigns/demo-campaign/publish-log",
        "/campaigns/demo-campaign/recheck",
        "/campaigns/demo-campaign/versions",
    ]

    for route in routes:
        response = client.get(route)
        assert response.status_code == 200
        assert "content-wrapper" in response.text


def test_artifacts_list_uses_table_components(client: TestClient) -> None:
    response = client.get("/campaigns/demo-campaign/artifacts")

    assert response.status_code == 200
    assert "Artifact filters" in response.text
    assert "No artifacts" in response.text
    assert "Showing 0 artifacts" in response.text
