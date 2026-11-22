import pytest
from engines.rights_guardian import monetization_guardian

def test_guardian_green_status():
    campaign = {
        "external_campaign_id": "C-1",
        "commercial_rights_granted": True,
        "youtube_allowed": True,
        "campaign_url": "https://marketplace.local/c-1"
    }
    commentary = {
        "full_script": "Watch closely as the strategy turns around! A brilliant move by the creator.",
        "word_count": 25
    }
    render = {
        "include_stickman": True,
        "include_subtitles": True,
        "duration_seconds": 35.0,
        "rendered_video_path": "/data/outputs/video_01.mp4",
        "duck_original_audio": True
    }
    meta = {
        "title": "Incredible Strategy Breakdown #Shorts"
    }

    report = monetization_guardian.evaluate_video_candidate(
        campaign_info=campaign,
        clip_info={"title": "Test"},
        commentary_info=commentary,
        render_info=render,
        metadata_info=meta,
        existing_video_hashes=[]
    )

    assert report.status == "GREEN"
    assert report.is_publishable is True
    assert len(report.checks) == 10

def test_guardian_red_status_missing_rights():
    campaign = {
        "commercial_rights_granted": False,  # Missing license
        "youtube_allowed": True
    }
    report = monetization_guardian.evaluate_video_candidate(
        campaign_info=campaign,
        clip_info={},
        commentary_info={"full_script": "A short sentence here.", "word_count": 20},
        render_info={"include_stickman": True, "duration_seconds": 30.0},
        metadata_info={"title": "Test Clip"}
    )

    assert report.status == "RED"
    assert report.is_publishable is False
    failed_check = [c for c in report.checks if c.check_name == "commercial_rights_grant"][0]
    assert failed_check.passed is False

def test_guardian_red_status_clickbait():
    campaign = {"commercial_rights_granted": True, "youtube_allowed": True}
    report = monetization_guardian.evaluate_video_candidate(
        campaign_info=campaign,
        clip_info={},
        commentary_info={"full_script": "Watch this strategy here now.", "word_count": 20},
        render_info={"include_stickman": True, "duration_seconds": 30.0},
        metadata_info={"title": "FREE MONEY 100% GLITCH UNLIMITED COINS"}
    )

    assert report.status == "RED"
    failed_check = [c for c in report.checks if c.check_name == "honest_metadata_standards"][0]
    assert failed_check.passed is False

def test_guardian_yellow_status_non_fatal():
    campaign = {"commercial_rights_granted": True, "youtube_allowed": True}
    # Video duration > 60s triggers warning
    report = monetization_guardian.evaluate_video_candidate(
        campaign_info=campaign,
        clip_info={},
        commentary_info={"full_script": "A thorough narrative detailing the entire sequence over a minute.", "word_count": 25},
        render_info={"include_stickman": True, "include_subtitles": True, "duration_seconds": 75.0, "duck_original_audio": True},
        metadata_info={"title": "Full Extended Breakdown"}
    )

    assert report.status == "YELLOW"
    assert report.is_publishable is False  # Yellow requires manual review
