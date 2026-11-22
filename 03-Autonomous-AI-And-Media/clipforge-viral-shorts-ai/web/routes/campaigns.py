from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from core.database import get_db
from core.models import Campaign, Creator, CampaignRule, RightsRecord
from engines.discovery import discovery_engine
from engines.campaign_evaluator import campaign_evaluator

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])

@router.get("")
def list_campaigns(
    status: Optional[str] = None,
    rights_only: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(Campaign)
    if status:
        query = query.filter(Campaign.status == status)
    if rights_only:
        query = query.filter(Campaign.commercial_rights_granted == True)

    campaigns = query.order_by(Campaign.id.desc()).all()
    results = []
    for c in campaigns:
        results.append({
            "id": c.id,
            "external_campaign_id": c.external_campaign_id,
            "campaign_name": c.campaign_name,
            "creator_name": c.creator.name if c.creator else "Unknown",
            "creator_handle": c.creator.handle if c.creator else None,
            "source_platform": c.source_platform,
            "reward_per_1k_views": c.reward_per_1k_views,
            "reward_per_100k_views": c.reward_per_100k_views,
            "reward_per_1m_views": c.reward_per_1m_views,
            "max_reward": c.max_reward,
            "currency": c.currency,
            "commercial_rights_granted": c.commercial_rights_granted,
            "youtube_allowed": c.youtube_allowed,
            "status": c.status,
            "deadline": c.deadline.isoformat() if c.deadline else None,
            "minimum_requirements": c.minimum_requirements,
            "payment_conditions": c.payment_conditions,
            "content_restrictions": c.content_restrictions
        })
    return results

@router.post("/scan")
async def trigger_scan(db: Session = Depends(get_db)):
    stats = await discovery_engine.scan_all_sources(db=db)
    return {"message": "Campaign scan completed", "stats": stats}

@router.post("/{campaign_id}/evaluate")
async def evaluate_campaign_endpoint(campaign_id: int, db: Session = Depends(get_db)):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    camp_dict = {
        "external_campaign_id": campaign.external_campaign_id,
        "campaign_name": campaign.campaign_name,
        "creator_name": campaign.creator.name if campaign.creator else "Creator",
        "reward_per_1k_views": campaign.reward_per_1k_views,
        "commercial_rights_granted": campaign.commercial_rights_granted,
        "youtube_allowed": campaign.youtube_allowed,
        "status": campaign.status,
        "original_video_links": [v.url for v in campaign.creator.source_videos] if campaign.creator else [],
        "minimum_requirements": campaign.minimum_requirements,
        "payment_conditions": campaign.payment_conditions,
        "deadline": campaign.deadline.isoformat() if campaign.deadline else None
    }

    result = await campaign_evaluator.evaluate_campaign(camp_dict)
    return result.dict()
