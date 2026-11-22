import hashlib
from datetime import datetime, date
from typing import Dict, Any, Optional, List
from pathlib import Path
from sqlalchemy.orm import Session
from core.config import settings
from core.database import SessionLocal
from core.models import FinalVideo, Upload, Channel, Setting
from core.logger import logger
from integrations.youtube_client import youtube_client, YouTubeUploadMetadata, YouTubePublishResult
from engines.gemini_engine import gemini_engine

class YouTubePublisherEngine:
    """
    Manages YouTube publishing lifecycle, daily upload quotas,
    duplicate prevention, and scheduled distribution.
    """

    def __init__(self):
        pass

    def check_daily_upload_quota(self, db: Session, channel_id: int) -> tuple[bool, int, int]:
        """
        Ensure publishing does not exceed daily configured limits.
        Returns (quota_available, today_uploads_count, daily_limit).
        """
        limit_setting = db.query(Setting).filter(Setting.key == "daily_publish_limit").first()
        daily_limit = int(limit_setting.value) if limit_setting else settings.DAILY_PUBLISH_LIMIT

        today_start = datetime.combine(date.today(), datetime.min.time())
        uploads_today = db.query(Upload).filter(
            Upload.channel_id == channel_id,
            Upload.created_at >= today_start,
            Upload.upload_status.in_(["published", "uploading"])
        ).count()

        quota_available = uploads_today < daily_limit
        return quota_available, uploads_today, daily_limit

    def check_duplicate_upload(self, db: Session, final_video_id: int) -> bool:
        """Verify video has not already been uploaded or queued."""
        existing = db.query(Upload).filter(
            Upload.final_video_id == final_video_id,
            Upload.upload_status.in_(["published", "uploading"])
        ).first()
        return existing is not None

    async def publish_video(
        self,
        final_video_id: int,
        channel_id: Optional[int] = None,
        schedule_time: Optional[datetime] = None,
        db: Optional[Session] = None
    ) -> YouTubePublishResult:
        """
        Execute publication workflow for a GREEN-certified final video.
        """
        close_on_exit = False
        if db is None:
            db = SessionLocal()
            close_on_exit = True

        try:
            final_vid = db.query(FinalVideo).filter(FinalVideo.id == final_video_id).first()
            if not final_vid:
                return YouTubePublishResult(status="failed", error_message="Final video record not found.")

            # 1. Monetization Guardian Enforcement
            if final_vid.monetization_status != "GREEN":
                return YouTubePublishResult(
                    status="failed",
                    error_message=f"Publishing blocked: Video has {final_vid.monetization_status} status. Only GREEN certified videos can be published."
                )

            # 2. Channel Resolution
            channel = None
            if channel_id:
                channel = db.query(Channel).filter(Channel.id == channel_id).first()
            if not channel:
                channel = db.query(Channel).filter(Channel.is_active == True).first()

            if not channel:
                # Create default channel placeholder if none registered
                channel = Channel(
                    channel_title="ClipForge Primary Channel",
                    youtube_channel_id="UC_CLIPFORGE_DEFAULT",
                    is_active=True
                )
                db.add(channel)
                db.flush()

            # 3. Check Daily Quota
            quota_ok, count_today, max_daily = self.check_daily_upload_quota(db, channel.id)
            if not quota_ok:
                return YouTubePublishResult(
                    status="failed",
                    error_message=f"Daily upload quota reached ({count_today}/{max_daily}). Publishing deferred."
                )

            # 4. Check Duplicates
            if self.check_duplicate_upload(db, final_vid.id):
                return YouTubePublishResult(
                    status="failed",
                    error_message="Duplicate upload prevented: This video is already published or in progress."
                )

            # 5. Generate YouTube Metadata via Gemini
            clip = final_vid.clip
            creator_name = clip.project.campaign.creator.name if clip and clip.project and clip.project.campaign and clip.project.campaign.creator else "Featured Creator"
            campaign_url = clip.project.campaign.campaign_url if clip and clip.project and clip.project.campaign else ""

            meta_raw = await gemini_engine.generate_youtube_metadata({
                "clip_title": clip.title if clip else "Epic Highlight",
                "creator_name": creator_name,
                "source_url": campaign_url
            })

            upload_record = Upload(
                channel_id=channel.id,
                final_video_id=final_vid.id,
                title=meta_raw.get("title", f"Clip Highlight #{final_vid.id} #Shorts")[:100],
                description=meta_raw.get("description", "Produced with ClipForge AI"),
                tags_json=str(meta_raw.get("tags", ["shorts", "highlights"])),
                privacy_status="public",
                upload_status="uploading"
            )
            db.add(upload_record)
            db.commit()

            # 6. Execute Upload via Client
            video_path = Path(final_vid.rendered_video_path)
            thumb_path = Path(final_vid.thumbnail_path) if final_vid.thumbnail_path else None

            upload_meta = YouTubeUploadMetadata(
                title=upload_record.title,
                description=upload_record.description,
                tags=meta_raw.get("tags", ["shorts"]),
                privacy_status="public",
                scheduled_publish_time=schedule_time
            )

            result = await youtube_client.upload_video(video_path, upload_meta, thumb_path)

            if result.status in ("published", "scheduled"):
                upload_record.upload_status = result.status
                upload_record.youtube_video_id = result.video_id
                upload_record.published_at = datetime.utcnow()
                db.commit()
                logger.info(f"Published video {final_vid.id} to YouTube with ID: {result.video_id}")
            else:
                upload_record.upload_status = "failed"
                upload_record.error_message = result.error_message
                db.commit()

            return result

        finally:
            if close_on_exit:
                db.close()

youtube_publisher = YouTubePublisherEngine()
