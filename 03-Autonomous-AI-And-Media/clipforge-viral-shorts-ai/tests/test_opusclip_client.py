import pytest
import asyncio
from integrations.opusclip_client import OpusClipClient
from engines.clip_evaluator import clip_evaluator

@pytest.mark.asyncio
async def test_opusclip_unconfigured_handling():
    # Test client without key
    client = OpusClipClient(api_key="")
    assert client.is_configured() is False

    proj = await client.create_project("Test Project")
    assert proj.status == "unconfigured"
    assert "not configured" in proj.error_message

    clips = await client.get_generated_clips("proj_123")
    assert len(clips) == 0

def test_clip_deduplication():
    # Two overlapping clips from same moment
    clips = [
        {"id": "c1", "title": "Moment A (full)", "start_time": 10.0, "end_time": 40.0, "virality_score": 85.0},
        {"id": "c2", "title": "Moment A (partial duplicate)", "start_time": 12.0, "end_time": 38.0, "virality_score": 75.0},
        {"id": "c3", "title": "Moment B (distinct)", "start_time": 60.0, "end_time": 85.0, "virality_score": 90.0},
    ]

    deduped = clip_evaluator.deduplicate_clips(clips, overlap_threshold=0.5)
    assert len(deduped) == 2
    ids = [c["id"] for c in deduped]
    assert "c3" in ids  # 90.0 score
    assert "c1" in ids  # 85.0 score
    assert "c2" not in ids  # Dropped due to overlap with c1

@pytest.mark.asyncio
async def test_clip_evaluation_thresholds():
    # Poor short clip
    short_clip = {"id": "c_short", "duration": 5.0, "virality_score": 80.0}
    res = await clip_evaluator.evaluate_single_clip(short_clip)
    assert res.is_suitable is False
    assert "too short" in res.rejection_reason

    # Normal high-quality clip
    good_clip = {"id": "c_good", "duration": 35.0, "virality_score": 85.0}
    res_good = await clip_evaluator.evaluate_single_clip(good_clip)
    assert res_good.is_suitable is True
    assert res_good.overall_score >= 65.0
