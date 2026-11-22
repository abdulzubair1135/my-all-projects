from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from core.database import get_db
from core.models import Analytics, Earnings, Upload, Campaign
from engines.analytics_engine import analytics_engine

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("/summary")
def get_analytics_summary(db: Session = Depends(get_db)):
    """Retrieve combined metrics, views, campaign payouts, and ad revenue."""
    financials = analytics_engine.get_consolidated_financial_summary(db)
    
    total_published = db.query(Upload).filter(Upload.upload_status == "published").count()
    total_campaigns = db.query(Campaign).count()

    return {
        **financials,
        "total_published_videos": total_published,
        "total_campaigns": total_campaigns
    }

@router.get("/earnings")
def get_earnings_breakdown(db: Session = Depends(get_db)):
    """List campaign earnings records."""
    earnings = db.query(Earnings).order_by(Earnings.id.desc()).all()
    results = []
    for e in earnings:
        results.append({
            "id": e.id,
            "campaign_id": e.campaign_id,
            "campaign_name": e.campaign.campaign_name if e.campaign else "Unknown",
            "total_views": e.total_views,
            "qualified_views": e.qualified_views,
            "reward_rate": e.reward_rate,
            "pending_amount": e.pending_amount,
            "approved_amount": e.approved_amount,
            "paid_amount": e.paid_amount,
            "currency": e.currency,
            "status": e.status,
            "payout_notes": e.payout_notes,
            "updated_at": e.updated_at.isoformat() if e.updated_at else None
        })
    return results

@router.get("/chart-data")
def get_chart_data(db: Session = Depends(get_db)):
    """Provide structured datasets for Chart.js dashboard charts."""
    # Build 7-day view progression from actual data
    records = db.query(Analytics).order_by(Analytics.recorded_at.asc()).all()
    
    labels = []
    views_data = []
    revenue_data = []

    for r in records[-14:]:  # last 14 entries
        labels.append(r.recorded_at.strftime("%b %d") if r.recorded_at else "Day")
        views_data.append(r.views)
        revenue_data.append(r.estimated_youtube_revenue)

    if not labels:
        labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        views_data = [0, 0, 0, 0, 0, 0, 0]
        revenue_data = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    return {
        "labels": labels,
        "views": views_data,
        "revenue": revenue_data
    }
