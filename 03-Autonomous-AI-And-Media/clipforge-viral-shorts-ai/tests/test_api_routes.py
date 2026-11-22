import pytest
from fastapi.testclient import TestClient
from web.app import app

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "ClipForge" in data["app"]

def test_campaigns_list_and_scan_endpoints():
    # Scan
    scan_res = client.post("/api/campaigns/scan")
    assert scan_res.status_code == 200
    assert "stats" in scan_res.json()

    # List
    list_res = client.get("/api/campaigns")
    assert list_res.status_code == 200
    campaigns = list_res.json()
    assert len(campaigns) > 0
    assert "campaign_name" in campaigns[0]

def test_stickman_states_and_asset_endpoints():
    states_res = client.get("/api/stickman/states")
    assert states_res.status_code == 200
    data = states_res.json()
    assert len(data["states"]) == 10
    assert "idle" in data["states"]
    assert "surprised" in data["states"]

    asset_res = client.get("/api/stickman/asset/idle?format=svg")
    assert asset_res.status_code == 200
    assert "image/svg+xml" in asset_res.headers["content-type"]

def test_analytics_and_settings_endpoints():
    analytics_res = client.get("/api/analytics/summary")
    assert analytics_res.status_code == 200
    data = analytics_res.json()
    assert "total_views" in data
    assert "campaign_revenue" in data
    assert "youtube_ad_revenue" in data

    settings_res = client.get("/api/settings")
    assert settings_res.status_code == 200
    s_data = settings_res.json()
    assert "settings" in s_data
    assert "integrations" in s_data

def test_task_queue_endpoint():
    tasks_res = client.get("/api/tasks")
    assert tasks_res.status_code == 200
    assert isinstance(tasks_res.json(), list)
