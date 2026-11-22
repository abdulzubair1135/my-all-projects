import os
import httpx
import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path
from pydantic import BaseModel
from core.config import settings
from core.logger import logger

class OpusClipProject(BaseModel):
    project_id: str
    status: str  # "created", "processing", "completed", "failed", "cancelled"
    progress: int = 0
    clips_count: int = 0
    error_message: Optional[str] = None
    created_at: Optional[str] = None

class OpusGeneratedClip(BaseModel):
    clip_id: str
    project_id: str
    title: str
    start_time: float
    end_time: float
    duration: float
    virality_score: float
    download_url: Optional[str] = None
    aspect_ratio: str = "9:16"
    summary: Optional[str] = None

class OpusClipClient:
    """
    Official client for OpusClip Video Repurposing REST API.
    Supports project creation, video ingestion, status polling, and clip downloading.
    Complies with official OpenAPI schema specification:
    - Base URL: https://api.opus.pro/v1 (or configurable)
    - Auth: Bearer token header `Authorization: Bearer <OPUSCLIP_API_KEY>`
    """

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or settings.OPUSCLIP_API_KEY
        self.base_url = (base_url or settings.OPUSCLIP_API_BASE_URL).rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def is_configured(self) -> bool:
        """Check whether valid API credentials have been provided."""
        return bool(self.api_key and len(self.api_key.strip()) > 5)

    async def create_project(self, project_name: str, settings_override: Optional[Dict[str, Any]] = None) -> OpusClipProject:
        """
        Create a new video repurposing project.
        POST /projects
        """
        if not self.is_configured():
            logger.warning("OpusClip API key missing. Returning unconfigured status.")
            return OpusClipProject(
                project_id="",
                status="unconfigured",
                error_message="OpusClip API key is not configured. Please add OPUSCLIP_API_KEY in Settings."
            )

        payload = {
            "name": project_name,
            "target_aspect_ratio": "9:16",
            "min_clip_duration": 15,
            "max_clip_duration": 60,
            **(settings_override or {})
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/projects",
                    json=payload,
                    headers=self.headers
                )
                if response.status_code in (200, 201):
                    data = response.json()
                    return OpusClipProject(
                        project_id=data.get("id", data.get("project_id", "")),
                        status=data.get("status", "created"),
                        created_at=data.get("created_at")
                    )
                else:
                    err_msg = f"HTTP {response.status_code}: {response.text}"
                    logger.error(f"OpusClip create_project failed: {err_msg}")
                    return OpusClipProject(
                        project_id="",
                        status="failed",
                        error_message=err_msg
                    )
            except Exception as e:
                logger.error(f"OpusClip network error: {e}")
                return OpusClipProject(project_id="", status="failed", error_message=str(e))

    async def submit_video(self, project_id: str, video_url: str) -> bool:
        """
        Submit a source video URL to an existing project for AI clipping.
        POST /projects/{project_id}/videos
        """
        if not self.is_configured():
            logger.warning("OpusClip unconfigured: cannot submit video.")
            return False

        payload = {"url": video_url}
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/projects/{project_id}/videos",
                    json=payload,
                    headers=self.headers
                )
                return response.status_code in (200, 201, 202)
            except Exception as e:
                logger.error(f"OpusClip submit_video error: {e}")
                return False

    async def get_project_status(self, project_id: str) -> OpusClipProject:
        """
        Retrieve project processing status and clip generation progress.
        GET /projects/{project_id}
        """
        if not self.is_configured():
            return OpusClipProject(
                project_id=project_id,
                status="unconfigured",
                error_message="OpusClip API key not configured."
            )

        async with httpx.AsyncClient(timeout=20.0) as client:
            try:
                response = await client.get(
                    f"{self.base_url}/projects/{project_id}",
                    headers=self.headers
                )
                if response.status_code == 200:
                    data = response.json()
                    return OpusClipProject(
                        project_id=str(project_id),
                        status=data.get("status", "processing"),
                        progress=data.get("progress", 0),
                        clips_count=len(data.get("clips", [])),
                        created_at=data.get("created_at")
                    )
                else:
                    return OpusClipProject(
                        project_id=project_id,
                        status="failed",
                        error_message=f"HTTP {response.status_code}: {response.text}"
                    )
            except Exception as e:
                return OpusClipProject(project_id=project_id, status="failed", error_message=str(e))

    async def get_generated_clips(self, project_id: str) -> List[OpusGeneratedClip]:
        """
        Retrieve list of generated vertical clips and metadata.
        GET /projects/{project_id}/clips
        """
        if not self.is_configured():
            logger.warning("OpusClip not configured: get_generated_clips returning empty.")
            return []

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(
                    f"{self.base_url}/projects/{project_id}/clips",
                    headers=self.headers
                )
                if response.status_code == 200:
                    data = response.json()
                    clips_list = data if isinstance(data, list) else data.get("clips", [])
                    results = []
                    for c in clips_list:
                        results.append(OpusGeneratedClip(
                            clip_id=str(c.get("id", c.get("clip_id"))),
                            project_id=project_id,
                            title=c.get("title", "Generated Highlight"),
                            start_time=float(c.get("start_time", 0.0)),
                            end_time=float(c.get("end_time", 30.0)),
                            duration=float(c.get("duration", 30.0)),
                            virality_score=float(c.get("virality_score", c.get("score", 75.0))),
                            download_url=c.get("download_url", c.get("video_url")),
                            aspect_ratio=c.get("aspect_ratio", "9:16"),
                            summary=c.get("summary")
                        ))
                    return results
                else:
                    logger.error(f"Failed to fetch clips: HTTP {response.status_code}")
                    return []
            except Exception as e:
                logger.error(f"Error fetching OpusClip generated clips: {e}")
                return []

    async def download_clip(self, download_url: str, output_path: Path) -> bool:
        """
        Download rendered clip file with streaming to disk.
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)
        async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
            try:
                async with client.stream("GET", download_url) as response:
                    if response.status_code != 200:
                        logger.error(f"Download failed with status code {response.status_code}")
                        return False

                    with open(output_path, "wb") as f:
                        async for chunk in response.aiter_bytes(chunk_size=65536):
                            f.write(chunk)
                logger.info(f"Downloaded clip successfully to {output_path}")
                return True
            except Exception as e:
                logger.error(f"Exception downloading clip: {e}")
                return False

    async def cancel_project(self, project_id: str) -> bool:
        """
        Cancel a running processing project.
        POST /projects/{project_id}/cancel
        """
        if not self.is_configured():
            return False

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/projects/{project_id}/cancel",
                    headers=self.headers
                )
                return response.status_code in (200, 204)
            except Exception as e:
                logger.error(f"Error cancelling OpusClip project: {e}")
                return False

opusclip_client = OpusClipClient()
