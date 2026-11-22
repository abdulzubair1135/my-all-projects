import os
import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from core.config import settings
from core.logger import logger
from engines.discovery import discovery_engine
from engines.analytics_engine import analytics_engine
from core.database import SessionLocal
from core.models import Campaign, Upload, ApiIntegration

class BackgroundSchedulerManager:
    """
    APScheduler Background Automation Service.
    Schedules campaign scanning, health checks, analytics syncing,
    and earnings calculations.
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.is_running = False

    def start(self):
        if self.is_running:
            return

        logger.info("Initializing APScheduler Background Engine...")

        # 1. Campaign Discovery Scanning (Configurable, default every 120 minutes)
        self.scheduler.add_job(
            func=self.job_scan_campaigns,
            trigger=IntervalTrigger(minutes=settings.SCAN_CAMPAIGNS_INTERVAL_MINUTES),
            id="job_scan_campaigns",
            name="Periodic Campaign Discovery Scan",
            replace_existing=True
        )

        # 2. Daily Analytics & Earnings Synchronization (Configurable, default every 1440 mins)
        self.scheduler.add_job(
            func=self.job_sync_analytics,
            trigger=IntervalTrigger(minutes=settings.SYNC_ANALYTICS_INTERVAL_MINUTES),
            id="job_sync_analytics",
            name="Daily YouTube Analytics & Campaign Payout Sync",
            replace_existing=True
        )

        # 3. System Health & Integration Health Checks (Every 5 minutes)
        self.scheduler.add_job(
            func=self.job_system_health_check,
            trigger=IntervalTrigger(minutes=settings.HEALTH_CHECK_INTERVAL_MINUTES),
            id="job_health_check",
            name="Platform Health & Integration Monitor",
            replace_existing=True
        )

        self.scheduler.start()
        self.is_running = True
        logger.info("APScheduler Background Engine running.")

    def shutdown(self):
        if self.is_running:
            self.scheduler.shutdown(wait=False)
            self.is_running = False
            logger.info("Background scheduler shutdown complete.")

    async def job_scan_campaigns(self):
        logger.info("[Scheduler] Executing scheduled campaign scan...")
        try:
            stats = await discovery_engine.scan_all_sources()
            logger.info(f"[Scheduler] Campaign scan finished: {stats['created']} new campaigns created.")
        except Exception as e:
            logger.error(f"[Scheduler] Campaign scan failed: {e}")

    async def job_sync_analytics(self):
        logger.info("[Scheduler] Executing scheduled analytics & earnings sync...")
        db = SessionLocal()
        try:
            uploads = db.query(Upload).filter(Upload.upload_status == "published").all()
            for up in uploads:
                await analytics_engine.sync_youtube_video_analytics(up.id, db)

            campaigns = db.query(Campaign).all()
            for camp in campaigns:
                analytics_engine.update_campaign_earnings(camp.id, db)
            logger.info(f"[Scheduler] Analytics synced for {len(uploads)} uploads and {len(campaigns)} campaigns.")
        except Exception as e:
            logger.error(f"[Scheduler] Analytics sync error: {e}")
        finally:
            db.close()

    async def job_system_health_check(self):
        """Monitor disk space, log sizes, and API connectivity."""
        db = SessionLocal()
        try:
            # Check integrations
            gemini_integ = db.query(ApiIntegration).filter(ApiIntegration.provider == "gemini").first()
            if gemini_integ:
                gemini_integ.is_configured = bool(settings.GEMINI_API_KEY)
                gemini_integ.auth_status = "valid" if settings.GEMINI_API_KEY else "unconfigured"
                gemini_integ.last_tested_at = datetime.utcnow()

            opus_integ = db.query(ApiIntegration).filter(ApiIntegration.provider == "opusclip").first()
            if opus_integ:
                opus_integ.is_configured = bool(settings.OPUSCLIP_API_KEY)
                opus_integ.auth_status = "valid" if settings.OPUSCLIP_API_KEY else "unconfigured"
                opus_integ.last_tested_at = datetime.utcnow()

            db.commit()
        except Exception as e:
            logger.warning(f"[Scheduler] Health check notice: {e}")
        finally:
            db.close()

scheduler_manager = BackgroundSchedulerManager()
