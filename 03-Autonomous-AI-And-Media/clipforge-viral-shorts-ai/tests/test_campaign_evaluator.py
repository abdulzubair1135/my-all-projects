import pytest
import asyncio
from engines.campaign_evaluator import campaign_evaluator
from engines.gemini_engine import gemini_engine
from integrations.campaign_connectors.marketplace_connector import MarketplaceConnector

@pytest.mark.asyncio
async def test_marketplace_connector_scan():
    connector = MarketplaceConnector()
    campaigns = await connector.scan_campaigns(limit=10)
    assert len(campaigns) > 0
    assert campaigns[0].external_campaign_id == "MC-2026-001"
    assert campaigns[0].commercial_rights_granted is True
    assert campaigns[0].reward_per_1k_views > 0

@pytest.mark.asyncio
async def test_campaign_evaluator_mandatory_rejection_without_rights():
    # Campaign without commercial rights
    unauthorized_campaign = {
        "external_campaign_id": "TEST-UNAUTH",
        "campaign_name": "Unauthorized Video Clips",
        "commercial_rights_granted": False,
        "youtube_allowed": True,
        "status": "active",
        "original_video_links": ["https://youtube.com/watch?v=123"],
        "minimum_requirements": "Test",
        "payment_conditions": "Test",
        "reward_per_1k_views": 10.0
    }

    result = await campaign_evaluator.evaluate_campaign(unauthorized_campaign)
    assert result.eligibility == "ineligible"
    assert result.recommendation == "reject"
    assert result.mandatory_checks_passed is False
    assert "Commercial clipping rights are not explicitly granted" in result.reason

@pytest.mark.asyncio
async def test_campaign_evaluator_mandatory_rejection_without_youtube_allowed():
    # Campaign where YouTube is forbidden
    no_yt_campaign = {
        "external_campaign_id": "TEST-NO-YT",
        "campaign_name": "TikTok Only Campaign",
        "commercial_rights_granted": True,
        "youtube_allowed": False,
        "status": "active",
        "original_video_links": ["https://youtube.com/watch?v=123"],
        "minimum_requirements": "Test",
        "payment_conditions": "Test",
        "reward_per_1k_views": 10.0
    }

    result = await campaign_evaluator.evaluate_campaign(no_yt_campaign)
    assert result.eligibility == "ineligible"
    assert result.recommendation == "reject"
    assert result.mandatory_checks_passed is False

@pytest.mark.asyncio
async def test_campaign_evaluator_eligible_campaign():
    # High-paying authorized campaign
    valid_campaign = {
        "external_campaign_id": "MC-2026-001",
        "campaign_name": "CyberTech AI Showcase",
        "creator_name": "Dr. Marcus Vance",
        "commercial_rights_granted": True,
        "youtube_allowed": True,
        "status": "active",
        "original_video_links": ["https://youtube.com/watch?v=123"],
        "minimum_requirements": "Reframing 9:16 vertical, attribution in description",
        "payment_conditions": "$12.50 per 1k views on 30 day window",
        "reward_per_1k_views": 12.50
    }

    result = await campaign_evaluator.evaluate_campaign(valid_campaign)
    assert result.eligibility == "eligible"
    assert result.recommendation == "select"
    assert result.mandatory_checks_passed is True
    assert result.campaign_score >= 70.0

@pytest.mark.asyncio
async def test_gemini_commentary_generation():
    context = {
        "title": "Epic Speedrun Level 5",
        "creator_name": "Pulse League",
        "duration": 25.0
    }
    commentary = await gemini_engine.generate_commentary(context)
    assert "hook" in commentary
    assert "body_commentary" in commentary
    assert "closing_statement" in commentary
    assert len(commentary["hook"]) > 5
    assert len(commentary["full_script"]) > 20
