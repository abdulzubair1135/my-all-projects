import pytest
from core.database import SessionLocal
from core.models import Channel, Upload, Setting, FinalVideo, Clip, ClipProject, Campaign, SourceVideo
from engines.youtube_publisher import youtube_publisher
from integrations.youtube_client import youtube_client

def test_youtube_client_unconfigured_status():
    client = youtube_client
    if not client.is_configured():
        assert client.get_authenticated_service() is None

def test_youtube_daily_quota_checking():
    db = SessionLocal()
    channel = db.query(Channel).first()
    if not channel:
        channel = Channel(channel_title="Test Quota Channel", youtube_channel_id="UC_TEST_Q", is_active=True)
        db.add(channel)
        db.commit()
        db.refresh(channel)

    quota_ok, count_today, max_daily = youtube_publisher.check_daily_upload_quota(db, channel.id)
    assert quota_ok is True
    assert max_daily >= 1
    assert count_today >= 0
    db.close()

def test_prevent_publishing_non_green_video():
    import asyncio
    db = SessionLocal()

    # 1. Source Video
    src = SourceVideo(title="Test Source", url="https://youtube.com/watch?v=123")
    db.add(src)
    db.flush()

    # 2. Campaign
    camp = Campaign(
        external_campaign_id="CAMP-RED-TEST",
        source_platform="test",
        campaign_name="Test Campaign",
        commercial_rights_granted=False
    )
    db.add(camp)
    db.flush()

    # 3. Clip Project
    proj = ClipProject(campaign_id=camp.id, source_video_id=src.id, status="completed")
    db.add(proj)
    db.flush()

    # 4. Clip
    clip = Clip(project_id=proj.id, start_time=0.0, end_time=15.0, duration=15.0, status="raw")
    db.add(clip)
    db.flush()

    # 5. Final Video
    final_vid = FinalVideo(
        clip_id=clip.id,
        rendered_video_path="/data/outputs/red_video.mp4",
        monetization_status="RED"
    )
    db.add(final_vid)
    db.commit()

    async def run():
        res = await youtube_publisher.publish_video(final_vid.id, db=db)
        assert res.status == "failed"
        assert "Only GREEN certified videos can be published" in res.error_message

    asyncio.run(run())

    # Cleanup
    db.delete(final_vid)
    db.delete(clip)
    db.delete(proj)
    db.delete(camp)
    db.delete(src)
    db.commit()
    db.close()
