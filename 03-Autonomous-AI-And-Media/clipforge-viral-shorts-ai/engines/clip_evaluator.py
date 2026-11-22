from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from core.logger import logger
from engines.gemini_engine import gemini_engine

class ClipEvaluationResult(BaseModel):
    clip_id: str
    overall_score: float = Field(..., ge=0, le=100)
    hook_strength: float = Field(..., ge=0, le=100)
    story_continuity: float = Field(..., ge=0, le=100)
    audio_clarity: float = Field(..., ge=0, le=100)
    visual_clarity: float = Field(..., ge=0, le=100)
    emotional_engagement: float = Field(..., ge=0, le=100)
    originality_potential: float = Field(..., ge=0, le=100)
    is_suitable: bool
    rejection_reason: Optional[str] = None
    evaluation_reason: str

class ClipEvaluatorEngine:
    """
    Evaluates generated clips on virality metrics, technical quality,
    original contribution potential, and deduplication.
    """

    def __init__(self, min_overall_score: float = 65.0, min_hook_strength: float = 60.0):
        self.min_overall_score = min_overall_score
        self.min_hook_strength = min_hook_strength

    async def evaluate_single_clip(self, clip_data: Dict[str, Any]) -> ClipEvaluationResult:
        """
        Evaluate a single candidate clip.
        """
        clip_id = str(clip_data.get("id", clip_data.get("external_clip_id", "clip-unknown")))
        virality_score = float(clip_data.get("virality_score", 70.0))
        duration = float(clip_data.get("duration", 30.0))

        # Check technical thresholds
        if duration < 10.0:
            return ClipEvaluationResult(
                clip_id=clip_id,
                overall_score=30.0,
                hook_strength=30.0,
                story_continuity=20.0,
                audio_clarity=70.0,
                visual_clarity=70.0,
                emotional_engagement=30.0,
                originality_potential=40.0,
                is_suitable=False,
                rejection_reason="Duration too short (< 10 seconds) for complete narrative",
                evaluation_reason="Short duration lacks required context."
            )

        if duration > 90.0:
            return ClipEvaluationResult(
                clip_id=clip_id,
                overall_score=40.0,
                hook_strength=45.0,
                story_continuity=50.0,
                audio_clarity=70.0,
                visual_clarity=70.0,
                emotional_engagement=40.0,
                originality_potential=50.0,
                is_suitable=False,
                rejection_reason="Duration exceeds maximum YouTube Shorts limit (> 60-90s)",
                evaluation_reason="Duration incompatible with vertical shorts standards."
            )

        # Gemini-assisted evaluation
        gemini_result = await gemini_engine.evaluate_clip(clip_data)

        overall = float(gemini_result.get("overall_score", virality_score))
        hook = float(gemini_result.get("hook_strength", virality_score))
        story = float(gemini_result.get("story_continuity", 80.0))
        audio = float(gemini_result.get("audio_clarity", 85.0))
        visual = float(gemini_result.get("visual_clarity", 88.0))
        engagement = float(gemini_result.get("emotional_engagement", virality_score))
        orig_potential = float(gemini_result.get("originality_potential", 80.0))

        is_suitable = (overall >= self.min_overall_score) and (hook >= self.min_hook_strength)

        return ClipEvaluationResult(
            clip_id=clip_id,
            overall_score=overall,
            hook_strength=hook,
            story_continuity=story,
            audio_clarity=audio,
            visual_clarity=visual,
            emotional_engagement=engagement,
            originality_potential=orig_potential,
            is_suitable=is_suitable,
            rejection_reason=None if is_suitable else f"Score {overall} below threshold {self.min_overall_score}",
            evaluation_reason=gemini_result.get("reason", "Clip approved for commentary enhancement.")
        )

    def deduplicate_clips(self, clips: List[Dict[str, Any]], overlap_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        Filter out nearly identical or heavily overlapping clips.
        Keeps the clip with the higher virality score when time overlap > threshold.
        """
        if not clips:
            return []

        # Sort clips by virality score descending
        sorted_clips = sorted(clips, key=lambda c: float(c.get("virality_score", 0.0)), reverse=True)
        selected: List[Dict[str, Any]] = []

        for candidate in sorted_clips:
            c_start = float(candidate.get("start_time", 0.0))
            c_end = float(candidate.get("end_time", c_start + 1.0))
            c_dur = max(1.0, c_end - c_start)

            is_duplicate = False
            for accepted in selected:
                a_start = float(accepted.get("start_time", 0.0))
                a_end = float(accepted.get("end_time", a_start + 1.0))

                # Calculate overlap interval
                overlap_start = max(c_start, a_start)
                overlap_end = min(c_end, a_end)
                overlap_len = max(0.0, overlap_end - overlap_start)

                if overlap_len / c_dur >= overlap_threshold:
                    is_duplicate = True
                    logger.info(f"Skipping overlapping clip '{candidate.get('title')}' ({overlap_len:.1f}s overlap with '{accepted.get('title')}')")
                    break

            if not is_duplicate:
                selected.append(candidate)

        return selected

clip_evaluator = ClipEvaluatorEngine()
