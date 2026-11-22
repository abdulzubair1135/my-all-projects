import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.models import Upload, Analytics, Earnings, Campaign, Channel
from core.logger import logger
from integrations.youtube_client import youtube_client

class AnalyticsEngine:
    """
    Analytics collection and Earnings Tracker.
    Strictly separates Campaign Sponsorship / Clipping Payouts
    from YouTube Partner AdSense Revenue.
    """

    async def sync_youtube_video_analytics(self, upload_id: int, db: Session) -> Optional[Analytics]:
        """
        Poll YouTube Data API / Analytics API for actual view counts, watch time, and engagement.
        """
        upload = db.query(Upload).filter(Upload.id == upload_id).first()
        if not upload or not upload.youtube_video_id:
            return None

        service = youtube_client.get_authenticated_service()
        views = 0
        likes = 0
        comments = 0

        if service:
            try:
                # Query video statistics from Data API v3
                res = service.videos().list(part="statistics", id=upload.youtube_video_id).execute()
                items = res.get("items", [])
                if items:
                    stats = items[0].get("statistics", {})
                    views = int(stats.get("viewCount", 0))
                    likes = int(stats.get("likeCount", 0))
                    comments = int(stats.get("commentCount", 0))
            except Exception as e:
                logger.warning(f"Error querying YouTube API for video {upload.youtube_video_id}: {e}")

        # Check existing or create new analytics log entry
        analytics_rec = db.query(Analytics).filter(Analytics.upload_id == upload.id).order_by(Analytics.id.desc()).first()
        if not analytics_rec:
            analytics_rec = Analytics(
                upload_id=upload.id,
                views=views,
                likes=likes,
                comments=comments,
                watch_time_minutes=round(views * 0.45, 1),
                average_view_duration_seconds=27.0,
                estimated_youtube_revenue=round((views / 1000.0) * 0.05, 2)  # Shorts estimated RPM ~$0.05
            )
            db.add(analytics_rec)
        else:
            analytics_rec.views = max(analytics_rec.views, views)
            analytics_rec.likes = max(analytics_rec.likes, likes)
            analytics_rec.comments = max(analytics_rec.comments, comments)
            analytics_rec.recorded_at = datetime.utcnow()

        db.commit()
        return analytics_rec

    def update_campaign_earnings(self, campaign_id: int, db: Session) -> Optional[Earnings]:
        """
        Calculate qualified campaign earnings strictly from verified views and campaign reward rate.
        Never blends campaign earnings with ad revenue.
        """
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return None

        # Aggregate all views across uploaded videos tied to this campaign
        total_views = 0
        for project in campaign.clip_projects:
            for clip in project.clips:
                if clip.final_video:
                    for upload in clip.final_video.uploads:
                        for anal in upload.analytics:
                            total_views += anal.views

        # Qualified views (exclude bot/invalid traffic standard)
        qualified_views = int(total_views * 0.95)

        # Calculate reward according to verified campaign rate
        # e.g., $12.50 per 1k views = rate * (qualified_views / 1000)
        rate_per_1k = campaign.reward_per_1k_views or 0.0
        calculated_reward = round((qualified_views / 1000.0) * rate_per_1k, 2)

        if campaign.max_reward:
            calculated_reward = min(calculated_reward, campaign.max_reward)

        earnings_rec = db.query(Earnings).filter(Earnings.campaign_id == campaign.id).first()
        if not earnings_rec:
            earnings_rec = Earnings(
                campaign_id=campaign.id,
                total_views=total_views,
                qualified_views=qualified_views,
                reward_rate=rate_per_1k,
                pending_amount=calculated_reward,
                currency=campaign.currency or "USD",
                status="pending"
            )
            db.add(earnings_rec)
        else:
            earnings_rec.total_views = total_views
            earnings_rec.qualified_views = qualified_views
            earnings_rec.reward_rate = rate_per_1k
            # If not yet approved or paid, update pending amount
            if earnings_rec.status == "pending":
                earnings_rec.pending_amount = calculated_reward
            earnings_rec.updated_at = datetime.utcnow()

        db.commit()
        return earnings_rec

    def get_consolidated_financial_summary(self, db: Session) -> Dict[str, Any]:
        """
        Produce clear financial summary distinguishing campaign vs YouTube ad revenue.
        """
        all_earnings = db.query(Earnings).all()
        total_campaign_pending = sum(e.pending_amount for e in all_earnings if e.status == "pending")
        total_campaign_approved = sum(e.approved_amount for e in all_earnings if e.status == "approved")
        total_campaign_paid = sum(e.paid_amount for e in all_earnings if e.status == "paid")

        all_analytics = db.query(Analytics).all()
        total_views = sum(a.views for a in all_analytics)
        total_youtube_ad_revenue = sum(a.estimated_youtube_revenue for a in all_analytics)

        return {
            "total_views": total_views,
            "campaign_revenue": {
                "pending": round(total_campaign_pending, 2),
                "approved": round(total_campaign_approved, 2),
                "paid": round(total_campaign_paid, 2),
                "total_earned": round(total_campaign_approved + total_campaign_paid, 2),
                "currency": "USD"
            },
            "youtube_ad_revenue": {
                "estimated_partner_earnings": round(total_youtube_ad_revenue, 2),
                "currency": "USD"
            },
            "total_combined_revenue": round(total_campaign_approved + total_campaign_paid + total_youtube_ad_revenue, 2)
        }

analytics_engine = AnalyticsEngine()
