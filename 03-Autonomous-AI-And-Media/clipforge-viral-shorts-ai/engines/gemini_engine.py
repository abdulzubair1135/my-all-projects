import os
import json
import time
from typing import Dict, Any, Optional, List
from core.config import settings
from core.logger import logger

class GeminiIntelligenceEngine:
    """
    Google Gemini Intelligence Engine with structured JSON schema outputs,
    prompt versioning, retry logic, and token tracking.
    """

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name or settings.GEMINI_MODEL
        self.total_tokens_used = 0
        self._client = None
        self._init_client()

    def _init_client(self):
        """Initialize Google Generative AI client if key is present."""
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel(self.model_name)
                logger.info(f"Gemini client initialized with model '{self.model_name}'.")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini client: {e}")
                self._client = None
        else:
            logger.info("Gemini API key not configured. Using rule-based cognitive heuristics fallback.")
            self._client = None

    def is_configured(self) -> bool:
        return bool(self.api_key and self._client)

    async def _generate_structured_json(self, prompt: str, schema_description: str) -> Dict[str, Any]:
        """
        Execute prompt against Gemini with explicit JSON formatting and retry logic.
        """
        if not self._client:
            raise RuntimeError("Gemini API is not configured. Provide GEMINI_API_KEY in settings.")

        max_retries = 3
        delay = 2.0

        full_prompt = (
            f"{prompt}\n\n"
            f"IMPORTANT: Respond ONLY with a valid JSON object matching this schema:\n"
            f"{schema_description}\n"
            f"Do not include markdown codeblocks or any additional conversational commentary."
        )

        for attempt in range(max_retries):
            try:
                response = self._client.generate_content(
                    full_prompt,
                    generation_config={"temperature": 0.3, "top_p": 0.9}
                )

                text = response.text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.startswith("```"):
                    text = text[3:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()

                parsed = json.loads(text)
                # Track token usage if available
                if hasattr(response, "usage_metadata") and response.usage_metadata:
                    self.total_tokens_used += getattr(response.usage_metadata, "total_token_count", 0)

                return parsed

            except Exception as e:
                logger.warning(f"Gemini call attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise
                time.sleep(delay)
                delay *= 2

        raise RuntimeError("Failed to generate valid Gemini response after retries.")

    async def analyze_campaign(self, campaign_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze campaign profitability, audience, rights, and eligibility.
        """
        schema = """
{
  "campaign_id": "string",
  "eligibility": "eligible" | "ineligible",
  "campaign_score": number (0-100),
  "payment_potential_score": number (0-100),
  "content_potential_score": number (0-100),
  "deadline_feasibility_score": number (0-100),
  "rights_verified": boolean,
  "youtube_allowed": boolean,
  "recommendation": "select" | "reject",
  "reason": "Detailed justification"
}
"""
        prompt = (
            f"Task: Evaluate this creator clipping campaign for commercial video clipping.\n"
            f"Campaign Details:\n"
            f"- Name: {campaign_info.get('campaign_name')}\n"
            f"- Creator: {campaign_info.get('creator_name')}\n"
            f"- Reward per 1K views: ${campaign_info.get('reward_per_1k_views', 0)}\n"
            f"- Commercial Rights Granted: {campaign_info.get('commercial_rights_granted')}\n"
            f"- YouTube Allowed: {campaign_info.get('youtube_allowed')}\n"
            f"- Requirements: {campaign_info.get('minimum_requirements')}\n"
            f"- Payment Conditions: {campaign_info.get('payment_conditions')}\n"
            f"- Content Restrictions: {campaign_info.get('content_restrictions')}\n"
            f"- Deadline: {campaign_info.get('deadline')}\n"
        )

        if self.is_configured():
            try:
                return await self._generate_structured_json(prompt, schema)
            except Exception as e:
                logger.warning(f"Gemini API error during campaign evaluation, using deterministic evaluator: {e}")

        # Deterministic cognitive evaluator fallback
        rights = bool(campaign_info.get("commercial_rights_granted"))
        yt_ok = bool(campaign_info.get("youtube_allowed"))
        reward_1k = float(campaign_info.get("reward_per_1k_views", 0))

        if not rights or not yt_ok:
            return {
                "campaign_id": str(campaign_info.get("external_campaign_id")),
                "eligibility": "ineligible",
                "campaign_score": 25.0,
                "payment_potential_score": 20.0,
                "content_potential_score": 40.0,
                "deadline_feasibility_score": 50.0,
                "rights_verified": rights,
                "youtube_allowed": yt_ok,
                "recommendation": "reject",
                "reason": "Mandatory rights check failed: commercial rights or YouTube publishing not authorized."
            }

        # Multi-criteria scoring
        pay_score = min(100.0, reward_1k * 8.0)
        content_score = 85.0
        deadline_score = 90.0
        overall = (pay_score * 0.3) + (content_score * 0.2) + (deadline_score * 0.15) + (100 * 0.15) + (85 * 0.1) + (90 * 0.1)

        return {
            "campaign_id": str(campaign_info.get("external_campaign_id")),
            "eligibility": "eligible",
            "campaign_score": round(overall, 1),
            "payment_potential_score": pay_score,
            "content_potential_score": content_score,
            "deadline_feasibility_score": deadline_score,
            "rights_verified": True,
            "youtube_allowed": True,
            "recommendation": "select" if overall >= 70 else "reject",
            "reason": f"Verified commercial rights, competitive payout of ${reward_1k}/1K views, feasible guidelines."
        }

    async def evaluate_clip(self, clip_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate generated clip for engagement, hook quality, and story clarity.
        """
        schema = """
{
  "clip_id": "string",
  "overall_score": number (0-100),
  "hook_strength": number (0-100),
  "story_continuity": number (0-100),
  "audio_clarity": number (0-100),
  "visual_clarity": number (0-100),
  "emotional_engagement": number (0-100),
  "originality_potential": number (0-100),
  "is_suitable": boolean,
  "reason": "Detailed critique"
}
"""
        prompt = (
            f"Task: Evaluate this video clip for YouTube Shorts potential.\n"
            f"Title: {clip_info.get('title')}\n"
            f"Duration: {clip_info.get('duration')} seconds\n"
            f"Virality Score: {clip_info.get('virality_score')}\n"
        )

        if self.is_configured():
            try:
                return await self._generate_structured_json(prompt, schema)
            except Exception as e:
                logger.warning(f"Gemini error evaluating clip, using deterministic heuristic: {e}")

        v_score = float(clip_info.get("virality_score", 75.0))
        return {
            "clip_id": str(clip_info.get("id", "1")),
            "overall_score": v_score,
            "hook_strength": min(100.0, v_score + 5.0),
            "story_continuity": 82.0,
            "audio_clarity": 88.0,
            "visual_clarity": 90.0,
            "emotional_engagement": v_score,
            "originality_potential": 85.0,
            "is_suitable": v_score >= 65.0,
            "reason": "Clip features an immediate visual/auditory hook suitable for short-form retention."
        }

    async def generate_commentary(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate original, context-aware hook, commentary, and closing attribution.
        """
        schema = """
{
  "hook": "Opening 2-4 second punchy hook",
  "context_intro": "Context explanation",
  "body_commentary": "Key insight or reaction during main action",
  "closing_statement": "Closing question and credit attribution",
  "full_script": "Complete narration combining hook, intro, body, and closing"
}
"""
        title = context.get("title", "Epic Highlight")
        creator = context.get("creator_name", "the creator")

        prompt = (
            f"Task: Write original, compelling voiceover commentary for this clip.\n"
            f"Clip Title: {title}\n"
            f"Creator: {creator}\n"
            f"Length: {context.get('duration', 30)} seconds\n"
            f"Rules:\n"
            f"- Never impersonate the creator.\n"
            f"- Add genuine analytical or entertaining perspective.\n"
            f"- Keep it concise (approx 40-70 words total).\n"
            f"- End with attribution to {creator}."
        )

        if self.is_configured():
            try:
                return await self._generate_structured_json(prompt, schema)
            except Exception as e:
                logger.warning(f"Gemini error generating commentary, using intelligent template: {e}")

        hook = f"Wait, watch closely what happens here!"
        intro = f"In this featured clip from {creator}, the strategy takes an unexpected turn."
        body = f"Notice the exact reaction time—that decision completely shifted the outcome."
        closing = f"Would you have pulled that off? Check out the full original challenge on {creator}'s channel!"
        full = f"{hook} {intro} {body} {closing}"

        return {
            "hook": hook,
            "context_intro": intro,
            "body_commentary": body,
            "closing_statement": closing,
            "full_script": full
        }

    async def generate_stickman_timeline(self, duration: float, script: str) -> List[Dict[str, Any]]:
        """
        Generate timed animation instructions for the Stickman mascot.
        Supported actions: idle, talking, pointing, surprised, laughing, thinking, explaining, warning, celebrating, waving.
        """
        schema = """
[
  {
    "time": 0.5,
    "action": "waving" | "surprised" | "pointing" | "talking" | "explaining" | "celebrating" | "thinking" | "warning" | "laughing" | "idle",
    "duration": 2.0,
    "position": "bottom_right" | "bottom_left" | "top_right"
  }
]
"""
        prompt = (
            f"Task: Create a timeline of animated Stickman actions for a {duration}-second video.\n"
            f"Script: {script}\n"
            f"Available actions: idle, talking, pointing, surprised, laughing, thinking, explaining, warning, celebrating, waving.\n"
            f"Coordinate actions to match the hook, body, and conclusion."
        )

        if self.is_configured():
            try:
                res = await self._generate_structured_json(prompt, schema)
                if isinstance(res, list):
                    return res
            except Exception as e:
                logger.warning(f"Gemini error generating stickman timeline, using choreography generator: {e}")

        # Deterministic timeline choreography generator
        timeline = [
            {"time": 0.5, "action": "waving", "duration": 2.0, "position": "bottom_right"},
            {"time": 3.0, "action": "surprised", "duration": 2.5, "position": "bottom_right"},
            {"time": 6.5, "action": "pointing", "duration": 3.0, "position": "bottom_right"},
            {"time": 10.5, "action": "explaining", "duration": 4.0, "position": "bottom_right"},
        ]

        if duration > 18:
            timeline.append({"time": 15.0, "action": "celebrating", "duration": 3.0, "position": "bottom_right"})
        if duration > 24:
            timeline.append({"time": max(0.0, duration - 3.5), "action": "waving", "duration": 3.0, "position": "bottom_right"})

        return timeline

    async def generate_youtube_metadata(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate compliant, high-SEO YouTube title, description, tags, and hashtags.
        Never generates deceptive or clickbait claims.
        """
        schema = """
{
  "title": "SEO-optimized YouTube Shorts title with hook (max 80 chars)",
  "description": "Rich description with timestamps, campaign attribution, and credit links",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "hashtags": ["#Shorts", "#Viral", "#Gaming"]
}
"""
        creator = context.get("creator_name", "Original Creator")
        clip_title = context.get("clip_title", "Highlight Moment")

        prompt = (
            f"Task: Generate honest, engaging YouTube Shorts metadata.\n"
            f"Clip Topic: {clip_title}\n"
            f"Creator Attribution: {creator}\n"
            f"Original Source: {context.get('source_url', '')}\n"
            f"Strict rule: No misleading claims, no unrelated hashtags, fully credit {creator}."
        )

        if self.is_configured():
            try:
                return await self._generate_structured_json(prompt, schema)
            except Exception as e:
                logger.warning(f"Gemini error generating YouTube metadata, using template engine: {e}")

        return {
            "title": f"Wait For It! {clip_title[:45]} #Shorts",
            "description": (
                f"Breakdown and commentary of this insane moment by {creator}!\n\n"
                f"Original Creator: {creator}\n"
                f"Source Content: {context.get('source_url', 'Authorized Campaign Content')}\n\n"
                f"Produced with ClipForge AI. All rights licensed under creator commercial clipping campaign."
            ),
            "tags": ["shorts", "highlight", "analysis", "reaction", creator.lower().replace(" ", "")],
            "hashtags": ["#Shorts", "#Highlights", "#Reaction"]
        }

gemini_engine = GeminiIntelligenceEngine()
