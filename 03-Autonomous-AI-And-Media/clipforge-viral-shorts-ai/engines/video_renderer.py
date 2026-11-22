import os
import subprocess
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from core.config import settings
from core.logger import logger
from engines.stickman_engine import stickman_engine

class RenderJobRequest(BaseModel):
    clip_id: str
    source_clip_path: str
    voiceover_audio_path: Optional[str] = None
    subtitles_srt_path: Optional[str] = None
    stickman_timeline: Optional[List[Dict[str, Any]]] = None
    aspect_ratio: str = "9:16"  # "9:16" or "16:9"
    target_width: int = 1080
    target_height: int = 1920
    include_stickman: bool = True
    include_subtitles: bool = True
    duck_original_audio: bool = True
    output_filename: Optional[str] = None

class RenderJobResult(BaseModel):
    clip_id: str
    rendered_video_path: str
    thumbnail_path: str
    aspect_ratio: str
    resolution: str
    duration_seconds: float
    file_size_bytes: int
    success: bool
    error_message: Optional[str] = None

class VideoRendererEngine:
    """
    Production FFmpeg video compositor.
    Handles smart reframing (1080x1920 vertical / 1920x1080 horizontal),
    animated Stickman overlay sequencing, commentary audio ducking,
    styled subtitle burn-in, and thumbnail extraction.
    """

    def __init__(self, ffmpeg_bin: Optional[str] = None):
        self.ffmpeg_bin = ffmpeg_bin or settings.FFMPEG_BINARY

    def escape_filter_path(self, path: Path) -> str:
        """Escape Windows file paths for FFmpeg complex filter graphs."""
        # Replace backslashes with forward slashes and escape colon: C\:/path/to/file.srt
        path_str = str(path.resolve()).replace("\\", "/")
        if len(path_str) > 1 and path_str[1] == ":":
            path_str = path_str[0] + "\\:" + path_str[2:]
        return path_str

    async def get_video_info(self, video_path: Path) -> Dict[str, Any]:
        """Inspect video duration, resolution, and audio streams."""
        info = {"duration": 10.0, "width": 1920, "height": 1080, "has_audio": True}
        try:
            cmd = [self.ffmpeg_bin, "-i", str(video_path)]
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
            output = proc.stderr

            # Parse Duration
            if "Duration:" in output:
                dur_str = output.split("Duration:")[1].split(",")[0].strip()
                h, m, s = dur_str.split(":")
                info["duration"] = float(h) * 3600 + float(m) * 60 + float(s)

            # Parse Resolution
            if "Video:" in output:
                for line in output.split("\n"):
                    if "Video:" in line and "x" in line:
                        parts = line.split("Video:")[1].split(",")
                        for part in parts:
                            part = part.strip()
                            if "x" in part:
                                sub = part.split()[0]
                                if sub.count("x") == 1 and sub.replace("x", "").isdigit():
                                    w, h = sub.split("x")
                                    info["width"] = int(w)
                                    info["height"] = int(h)
                                    break

            # Parse Audio stream existence
            info["has_audio"] = "Audio:" in output
        except Exception as e:
            logger.warning(f"Error inspecting video info for {video_path}: {e}")
        return info

    async def render_video(self, request: RenderJobRequest) -> RenderJobResult:
        """
        Execute end-to-end rendering pipeline using FFmpeg.
        """
        clip_path = Path(request.source_clip_path)
        if not clip_path.exists():
            return RenderJobResult(
                clip_id=request.clip_id,
                rendered_video_path="",
                thumbnail_path="",
                aspect_ratio=request.aspect_ratio,
                resolution=f"{request.target_width}x{request.target_height}",
                duration_seconds=0.0,
                file_size_bytes=0,
                success=False,
                error_message=f"Source video file not found: {clip_path}"
            )

        video_info = await self.get_video_info(clip_path)
        out_name = request.output_filename or f"clip_{request.clip_id}_rendered.mp4"
        out_path = settings.OUTPUTS_DIR / out_name
        thumb_path = settings.OUTPUTS_DIR / f"thumb_{request.clip_id}.jpg"

        w = request.target_width
        h = request.target_height

        # Base inputs
        inputs = ["-i", str(clip_path)]
        filter_complex = []
        current_input_idx = 1

        # Check if commentary voice audio is provided
        has_voice = False
        voice_input_idx = -1
        if request.voiceover_audio_path and Path(request.voiceover_audio_path).exists():
            inputs.extend(["-i", str(request.voiceover_audio_path)])
            voice_input_idx = current_input_idx
            current_input_idx += 1
            has_voice = True

        # 1. Video Reframing (Center crop or letterbox/blur background to target aspect ratio)
        # For 9:16 vertical (1080x1920):
        # We scale video preserving aspect ratio, crop center, and format to 1080x1920
        reframing_filter = (
            f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1[base_v]"
        )
        filter_complex.append(reframing_filter)
        last_v_tag = "[base_v]"

        # 2. Stickman Compositor Overlays
        if request.include_stickman and request.stickman_timeline:
            stickman_inputs, stickman_filters, next_idx = stickman_engine.build_ffmpeg_filters(
                timeline=request.stickman_timeline,
                video_w=w,
                video_h=h,
                start_input_index=current_input_idx
            )
            inputs.extend(stickman_inputs)
            if stickman_filters:
                filter_complex.append(stickman_filters)
                last_v_tag = "[v_stick_final]"
            current_input_idx = next_idx

        # 3. Subtitles Burn-in
        if request.include_subtitles and request.subtitles_srt_path and Path(request.subtitles_srt_path).exists():
            escaped_srt = self.escape_filter_path(Path(request.subtitles_srt_path))
            sub_style = "FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,Outline=2,Alignment=2,MarginV=120"
            filter_complex.append(f"{last_v_tag}subtitles='{escaped_srt}':force_style='{sub_style}'[v_subbed]")
            last_v_tag = "[v_subbed]"

        # 4. Audio Mixing & Ducking
        # If voice is present and original video has audio: duck original audio to 25% and mix
        audio_map = []
        if has_voice:
            if video_info.get("has_audio"):
                filter_complex.append(
                    f"[0:a]volume=0.25[ducked_orig]; "
                    f"[{voice_input_idx}:a]volume=1.2[boosted_voice]; "
                    f"[ducked_orig][boosted_voice]amix=inputs=2:duration=first:dropout_transition=2[a_mixed]"
                )
                audio_map = ["-map", "[a_mixed]"]
            else:
                audio_map = ["-map", f"{voice_input_idx}:a"]
        else:
            if video_info.get("has_audio"):
                audio_map = ["-map", "0:a?"]

        # Final video stream tag
        video_map = ["-map", last_v_tag]

        full_filter_str = "; ".join(filter_complex)

        # Build FFmpeg command
        cmd = [
            self.ffmpeg_bin,
            "-y",
            *inputs,
            "-filter_complex", full_filter_str,
            *video_map,
            *audio_map,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "22",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
            str(out_path)
        ]

        logger.info(f"Rendering video {out_name} ({w}x{h})...")
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=120)
            if proc.returncode != 0:
                logger.error(f"FFmpeg render error: {proc.stderr}")
                return RenderJobResult(
                    clip_id=request.clip_id,
                    rendered_video_path="",
                    thumbnail_path="",
                    aspect_ratio=request.aspect_ratio,
                    resolution=f"{w}x{h}",
                    duration_seconds=0.0,
                    file_size_bytes=0,
                    success=False,
                    error_message=proc.stderr[:500]
                )

            # Generate Thumbnail at 1.5s mark
            thumb_cmd = [
                self.ffmpeg_bin,
                "-y",
                "-ss", "00:00:01.5",
                "-i", str(out_path),
                "-vframes", "1",
                "-q:v", "2",
                str(thumb_path)
            ]
            subprocess.run(thumb_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)

            rendered_info = await self.get_video_info(out_path)
            file_size = out_path.stat().st_size if out_path.exists() else 0

            return RenderJobResult(
                clip_id=request.clip_id,
                rendered_video_path=str(out_path),
                thumbnail_path=str(thumb_path),
                aspect_ratio=request.aspect_ratio,
                resolution=f"{w}x{h}",
                duration_seconds=rendered_info.get("duration", video_info.get("duration", 0.0)),
                file_size_bytes=file_size,
                success=True
            )

        except subprocess.TimeoutExpired:
            return RenderJobResult(
                clip_id=request.clip_id,
                rendered_video_path="",
                thumbnail_path="",
                aspect_ratio=request.aspect_ratio,
                resolution=f"{w}x{h}",
                duration_seconds=0.0,
                file_size_bytes=0,
                success=False,
                error_message="FFmpeg rendering process timed out after 120 seconds."
            )
        except Exception as e:
            logger.error(f"Render exception: {e}", exc_info=True)
            return RenderJobResult(
                clip_id=request.clip_id,
                rendered_video_path="",
                thumbnail_path="",
                aspect_ratio=request.aspect_ratio,
                resolution=f"{w}x{h}",
                duration_seconds=0.0,
                file_size_bytes=0,
                success=False,
                error_message=str(e)
            )

    async def generate_preview_frame(self, source_path: Path, output_frame: Path, timestamp: float = 1.0) -> bool:
        """Extract a single frame preview."""
        output_frame.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-ss", str(timestamp),
            "-i", str(source_path),
            "-vframes", "1",
            "-q:v", "2",
            str(output_frame)
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        return proc.returncode == 0 and output_frame.exists()

video_renderer = VideoRendererEngine()
