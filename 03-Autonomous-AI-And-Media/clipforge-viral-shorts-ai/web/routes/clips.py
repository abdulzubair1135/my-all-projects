from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from core.database import get_db
from core.models import Clip, ClipProject, ClipScore, Commentary, Animation, Voiceover, Campaign, SourceVideo
from integrations.opusclip_client import opusclip_client
from engines.clip_evaluator import clip_evaluator
from engines.commentary_engine import commentary_engine
from engines.stickman_engine import stickman_engine

router = APIRouter(prefix="/api/clips", tags=["clips"])

class CreateProjectRequest(BaseModel):
    campaign_id: int
    source_video_url: str
    project_name: Optional[str] = "ClipForge Repurpose Project"

@router.get("")
def list_clips(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Clip)
    if project_id:
        query = query.filter(Clip.project_id == project_id)
    if status:
        query = query.filter(Clip.status == status)

    clips = query.order_by(Clip.id.desc()).all()
    results = []
    for c in clips:
        results.append({
            "id": c.id,
            "project_id": c.project_id,
            "external_clip_id": c.external_clip_id,
            "title": c.title,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "duration": c.duration,
            "virality_score": c.virality_score,
            "status": c.status,
            "download_url": c.download_url,
            "has_commentary": c.commentary is not None,
            "has_animation": c.animation is not None,
            "has_voiceover": c.voiceover is not None,
            "has_final_video": c.final_video is not None,
            "monetization_status": c.final_video.monetization_status if c.final_video else None
        })
    return results

@router.post("/projects")
async def create_opusclip_project(req: CreateProjectRequest, db: Session = Depends(get_db)):
    campaign = db.query(Campaign).filter(Campaign.id == req.campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # 1. Source Video
    src = SourceVideo(
        creator_id=campaign.creator_id,
        platform="youtube",
        title=f"Source Footage for {campaign.campaign_name}",
        url=req.source_video_url,
        download_status="pending"
    )
    db.add(src)
    db.flush()

    # 2. Check OpusClip Client
    proj_result = await opusclip_client.create_project(project_name=req.project_name or campaign.campaign_name)
    
    project_rec = ClipProject(
        campaign_id=campaign.id,
        source_video_id=src.id,
        external_project_id=proj_result.project_id or f"proj_local_{campaign.id}",
        service_provider="opusclip",
        status=proj_result.status if proj_result.status != "unconfigured" else "created",
        error_message=proj_result.error_message
    )
    db.add(project_rec)
    db.commit()
    db.refresh(project_rec)

    # If API configured, submit video
    if opusclip_client.is_configured() and proj_result.project_id:
        await opusclip_client.submit_video(proj_result.project_id, req.source_video_url)

    return {
        "project_id": project_rec.id,
        "external_project_id": project_rec.external_project_id,
        "status": project_rec.status,
        "opusclip_configured": opusclip_client.is_configured(),
        "error_message": project_rec.error_message
    }

@router.get("/projects")
def list_projects(db: Session = Depends(get_db)):
    projects = db.query(ClipProject).order_by(ClipProject.id.desc()).all()
    results = []
    for p in projects:
        results.append({
            "id": p.id,
            "campaign_id": p.campaign_id,
            "campaign_name": p.campaign.campaign_name if p.campaign else None,
            "external_project_id": p.external_project_id,
            "service_provider": p.service_provider,
            "status": p.status,
            "clips_count": len(p.clips),
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "error_message": p.error_message
        })
    return results

@router.post("/{clip_id}/evaluate")
async def evaluate_clip_endpoint(clip_id: int, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")

    clip_dict = {
        "id": clip.id,
        "title": clip.title,
        "duration": clip.duration,
        "virality_score": clip.virality_score
    }
    result = await clip_evaluator.evaluate_single_clip(clip_dict)
    
    score_rec = db.query(ClipScore).filter(ClipScore.clip_id == clip.id).first()
    if not score_rec:
        score_rec = ClipScore(
            clip_id=clip.id,
            overall_score=result.overall_score,
            hook_strength=result.hook_strength,
            story_continuity=result.story_continuity,
            audio_clarity=result.audio_clarity,
            visual_clarity=result.visual_clarity,
            emotional_engagement=result.emotional_engagement,
            originality_potential=result.originality_potential,
            evaluation_reason=result.evaluation_reason
        )
        db.add(score_rec)
    else:
        score_rec.overall_score = result.overall_score
        score_rec.hook_strength = result.hook_strength
        score_rec.evaluation_reason = result.evaluation_reason

    db.commit()
    return result.dict()
