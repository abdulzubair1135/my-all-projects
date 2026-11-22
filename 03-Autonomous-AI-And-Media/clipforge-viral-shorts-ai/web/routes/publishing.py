from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel
from core.database import get_db
from core.models import Upload, FinalVideo, Channel
from engines.youtube_publisher import youtube_publisher
from integrations.youtube_client import youtube_client

router = APIRouter(prefix="/api/publishing", tags=["publishing"])

class ManualPublishRequest(BaseModel):
    final_video_id: int
    channel_id: Optional[int] = None
    schedule_time: Optional[datetime] = None

@router.get("/queue")
def get_publishing_queue(db: Session = Depends(get_db)):
    uploads = db.query(Upload).order_by(Upload.id.desc()).all()
    results = []
    for u in uploads:
        results.append({
            "id": u.id,
            "final_video_id": u.final_video_id,
            "youtube_video_id": u.youtube_video_id,
            "title": u.title,
            "privacy_status": u.privacy_status,
            "upload_status": u.upload_status,
            "published_at": u.published_at.isoformat() if u.published_at else None,
            "scheduled_at": u.scheduled_at.isoformat() if u.scheduled_at else None,
            "error_message": u.error_message,
            "view_url": f"https://www.youtube.com/watch?v={u.youtube_video_id}" if u.youtube_video_id else None
        })
    return results

@router.get("/status")
def get_publisher_status(db: Session = Depends(get_db)):
    channel = db.query(Channel).filter(Channel.is_active == True).first()
    quota_ok, count_today, max_daily = (True, 0, 5)
    if channel:
        quota_ok, count_today, max_daily = youtube_publisher.check_daily_upload_quota(db, channel.id)

    return {
        "youtube_configured": youtube_client.is_configured(),
        "daily_uploads_count": count_today,
        "daily_limit": max_daily,
        "quota_available": quota_ok,
        "channel": {
            "title": channel.channel_title if channel else "None Connected",
            "youtube_id": channel.youtube_channel_id if channel else None,
            "is_active": channel.is_active if channel else False
        }
    }

@router.get("/oauth/url")
def get_oauth_url():
    url = youtube_client.get_auth_url()
    if not url:
        return {
            "configured": False,
            "message": "client_secrets.json not found in project root. Place your Google Cloud OAuth client credentials in client_secrets.json."
        }
    return {"configured": True, "auth_url": url}

@router.get("/history")
def get_done_title_history():
    from core.history_tracker import history_manager
    return history_manager.get_history_summary()

@router.post("/publish")
async def trigger_publish(req: ManualPublishRequest, db: Session = Depends(get_db)):
    result = await youtube_publisher.publish_video(
        final_video_id=req.final_video_id,
        channel_id=req.channel_id,
        schedule_time=req.schedule_time,
        db=db
    )
    return result.dict()
