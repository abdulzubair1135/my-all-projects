import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from core.config import settings
from core.logger import logger
from engines.gemini_engine import gemini_engine

class StickmanAnimationEngine:
    """
    Translates AI animation cues into visual overlay parameters and FFmpeg overlay filters.
    Manages 10 distinct expressive states with precise timing and screen coordinates.
    """

    STATES = [
        "idle", "talking", "pointing", "surprised", "laughing",
        "thinking", "explaining", "warning", "celebrating", "waving"
    ]

    def __init__(self):
        self.svg_dir = settings.STICKMAN_ASSETS_DIR
        self.png_dir = settings.STICKMAN_ASSETS_DIR / "png"
        self.png_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_png_assets()

    def _ensure_png_assets(self):
        """Render transparent PNGs for all 10 states using PyMuPDF if not already generated."""
        try:
            import pymupdf
            for state in self.STATES:
                png_path = self.png_dir / f"{state}.png"
                svg_path = self.svg_dir / f"{state}.svg"
                if not png_path.exists() and svg_path.exists():
                    doc = pymupdf.open(str(svg_path))
                    pix = doc[0].get_pixmap(alpha=True, dpi=150)
                    pix.save(str(png_path))
            logger.info("Stickman PNG transparent assets verified.")
        except Exception as e:
            logger.warning(f"Error compiling Stickman PNG assets: {e}")

    def get_png_path(self, state: str) -> Path:
        state_clean = state.lower().strip()
        if state_clean not in self.STATES:
            state_clean = "idle"
        png_path = self.png_dir / f"{state_clean}.png"
        if not png_path.exists():
            self._ensure_png_assets()
        return png_path

    async def create_timeline(self, duration: float, script: str) -> List[Dict[str, Any]]:
        """
        Ask Gemini for context-aware Stickman animation timeline or fallback.
        """
        timeline = await gemini_engine.generate_stickman_timeline(duration, script)
        # Validate each item
        sanitized = []
        for item in timeline:
            action = str(item.get("action", "idle")).lower()
            if action not in self.STATES:
                action = "idle"
            t_start = max(0.0, float(item.get("time", 0.0)))
            t_dur = max(0.5, float(item.get("duration", 2.0)))
            pos = str(item.get("position", "bottom_right")).lower()
            if pos not in ["bottom_right", "bottom_left", "top_right"]:
                pos = "bottom_right"

            sanitized.append({
                "time": round(t_start, 2),
                "action": action,
                "duration": round(t_dur, 2),
                "position": pos
            })

        return sanitized

    def calculate_position(self, position: str, video_w: int, video_h: int, mascot_w: int = 220, mascot_h: int = 290) -> tuple[int, int]:
        """
        Compute pixel coordinates so the mascot never obscures center action.
        """
        if position == "bottom_left":
            x = 40
            y = video_h - mascot_h - 180  # Above YouTube Shorts bottom controls/captions
        elif position == "top_right":
            x = video_w - mascot_w - 40
            y = 120
        else:  # bottom_right (default)
            x = video_w - mascot_w - 40
            y = video_h - mascot_h - 180

        return x, y

    def build_ffmpeg_filters(
        self,
        timeline: List[Dict[str, Any]],
        video_w: int = 1080,
        video_h: int = 1920,
        mascot_w: int = 220,
        mascot_h: int = 290,
        start_input_index: int = 2
    ) -> tuple[List[str], str, int]:
        """
        Build FFmpeg inputs and complex filter string for multiple timed overlays.
        Returns:
        - additional_input_args: List of '-i', 'path/to/mascot.png'
        - filter_chain: Sub-filtergraph string chaining overlays
        - next_input_index: Next available stream index
        """
        input_args = []
        filter_steps = []
        current_input_index = start_input_index

        last_stream = "[base_v]"

        for idx, cue in enumerate(timeline):
            action = cue.get("action", "idle")
            png_file = self.get_png_path(action)
            t_start = cue.get("time", 0.0)
            t_end = t_start + cue.get("duration", 2.0)
            pos_name = cue.get("position", "bottom_right")
            x, y = self.calculate_position(pos_name, video_w, video_h, mascot_w, mascot_h)

            input_args.extend(["-i", str(png_file)])
            in_stream = f"[{current_input_index}:v]"
            out_stream = f"[v_stick_{idx}]" if idx < len(timeline) - 1 else "[v_stick_final]"

            # Scale the mascot and apply overlay with time bounds
            filter_steps.append(
                f"{in_stream}scale={mascot_w}:{mascot_h}[scaled_stick_{idx}]; "
                f"{last_stream}[scaled_stick_{idx}]overlay={x}:{y}:enable='between(t,{t_start},{t_end})'{out_stream}"
            )

            last_stream = out_stream
            current_input_index += 1

        filter_chain = "; ".join(filter_steps)
        return input_args, filter_chain, current_input_index

stickman_engine = StickmanAnimationEngine()
