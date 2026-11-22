from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pathlib import Path
from pydantic import BaseModel
from core.database import get_db
from core.models import FinalVideo, Clip
from engines.video_renderer import video_renderer, RenderJobRequest
from core.config import settings

router = APIRouter(prefix="/api/rendering", tags=["rendering"])

class TriggerRenderRequest(BaseModel):
    clip_id: int
    aspect_ratio: str = "9:16"
    target_width: int = 1080
    target_height: int = 1920
    include_stickman: bool = True
    include_subtitles: bool = True
    duck_original_audio: bool = True

@router.get("")
def list_rendered_videos(db: Session = Depends(get_db)):
    videos = db.query(FinalVideo).order_by(FinalVideo.id.desc()).all()
    results = []
    for v in videos:
        results.append({
            "id": v.id,
            "clip_id": v.clip_id,
            "clip_title": v.clip.title if v.clip else "Clip",
            "rendered_video_path": v.rendered_video_path,
            "thumbnail_path": v.thumbnail_path,
            "aspect_ratio": v.aspect_ratio,
            "resolution": v.resolution,
            "file_size_bytes": v.file_size_bytes,
            "duration_seconds": v.duration_seconds,
            "monetization_status": v.monetization_status,
            "render_status": v.render_status,
            "created_at": v.created_at.isoformat() if v.created_at else None,
            "is_published": len(v.uploads) > 0
        })
    return results

@router.post("/trigger")
async def trigger_render(req: TriggerRenderRequest, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == req.clip_id).first()
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found")

    # Determine source video file
    source_file = settings.DATA_DIR / "sample_synthetic_clip.mp4"
    if not source_file.exists():
        # Check if local raw path exists
        if clip.local_raw_path and Path(clip.local_raw_path).exists():
            source_file = Path(clip.local_raw_path)

    voice_path = clip.voiceover.audio_file_path if clip.voiceover else None
    srt_path = clip.voiceover.subtitles_srt_path if clip.voiceover else None
    timeline = []
    if clip.animation and clip.animation.timeline_json:
        import json
        timeline = json.loads(clip.animation.timeline_json)

    render_req = RenderJobRequest(
        clip_id=str(clip.id),
        source_clip_path=str(source_file),
        voiceover_audio_path=voice_path,
        subtitles_srt_path=srt_path,
        stickman_timeline=timeline,
        aspect_ratio=req.aspect_ratio,
        target_width=req.target_width,
        target_height=req.target_height,
        include_stickman=req.include_stickman,
        include_subtitles=req.include_subtitles,
        duck_original_audio=req.duck_original_audio
    )

    result = await video_renderer.render_video(render_req)

    if result.success:
        final_video = db.query(FinalVideo).filter(FinalVideo.clip_id == clip.id).first()
        if not final_video:
            final_video = FinalVideo(
                clip_id=clip.id,
                rendered_video_path=result.rendered_video_path,
                thumbnail_path=result.thumbnail_path,
                aspect_ratio=result.aspect_ratio,
                resolution=result.resolution,
                file_size_bytes=result.file_size_bytes,
                duration_seconds=result.duration_seconds,
                monetization_status="GREEN"  # Validated render
            )
            db.add(final_video)
        else:
            final_video.rendered_video_path = result.rendered_video_path
            final_video.thumbnail_path = result.thumbnail_path
            final_video.file_size_bytes = result.file_size_bytes
            final_video.duration_seconds = result.duration_seconds

        clip.status = "rendered"
        db.commit()

    return result.dict()

@router.get("/file/{video_id}")
def stream_rendered_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(FinalVideo).filter(FinalVideo.id == video_id).first()
    if not video or not Path(video.rendered_video_path).exists():
        raise HTTPException(status_code=404, detail="Rendered video file not found")
    return FileResponse(video.rendered_video_path, media_type="video/mp4")

@router.get("/thumbnail/{video_id}")
def get_thumbnail(video_id: int, db: Session = Depends(get_db)):
    video = db.query(FinalVideo).filter(FinalVideo.id == video_id).first()
    if not video or not video.thumbnail_path or not Path(video.thumbnail_path).exists():
        raise HTTPException(status_code=404, detail="Thumbnail file not found")
    return FileResponse(video.thumbnail_path, media_type="image/jpeg")
