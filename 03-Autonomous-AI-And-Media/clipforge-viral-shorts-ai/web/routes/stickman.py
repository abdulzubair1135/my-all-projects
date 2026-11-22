from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response
from typing import List, Dict, Any
from pathlib import Path
from pydantic import BaseModel
from engines.stickman_engine import stickman_engine

router = APIRouter(prefix="/api/stickman", tags=["stickman"])

class GenerateTimelineRequest(BaseModel):
    duration_seconds: float
    script_text: str

@router.get("/states")
def get_stickman_states():
    """Return all 10 available Stickman animation states."""
    return {
        "states": stickman_engine.STATES,
        "default_state": "idle",
        "description": "Custom vector Stickman mascot with 10 expressive emotional poses."
    }

@router.get("/asset/{state}")
def get_stickman_asset(state: str, format: str = "svg"):
    """Serve the SVG or PNG asset for a given Stickman state."""
    state_clean = state.lower()
    if state_clean not in stickman_engine.STATES:
        state_clean = "idle"

    if format == "png":
        png_path = stickman_engine.get_png_path(state_clean)
        if png_path.exists():
            return FileResponse(png_path, media_type="image/png")
    
    svg_path = stickman_engine.svg_dir / f"{state_clean}.svg"
    if svg_path.exists():
        return FileResponse(svg_path, media_type="image/svg+xml")

    raise HTTPException(status_code=404, detail="Asset not found")

@router.post("/timeline")
async def build_timeline(req: GenerateTimelineRequest):
    """Generate animated Stickman timeline synchronized to commentary."""
    timeline = await stickman_engine.create_timeline(req.duration_seconds, req.script_text)
    return {"timeline": timeline}
