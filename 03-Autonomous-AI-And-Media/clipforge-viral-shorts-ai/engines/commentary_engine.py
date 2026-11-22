from typing import Dict, Any, Optional
from pydantic import BaseModel
from core.logger import logger
from engines.gemini_engine import gemini_engine

class CommentaryScript(BaseModel):
    hook: str
    context_intro: str
    body_commentary: str
    closing_statement: str
    full_script: str
    word_count: int
    estimated_duration_seconds: float

class CommentaryEngine:
    """
    Context-aware commentary writing engine.
    Ensures ethical compliance:
    - Never impersonates creators.
    - Adds genuine transformation and educational/critical review.
    - Accurately attributes source creator.
    """

    async def generate_script(self, context: Dict[str, Any]) -> CommentaryScript:
        logger.info(f"Generating original commentary script for: {context.get('title')}")
        raw_result = await gemini_engine.generate_commentary(context)

        hook = raw_result.get("hook", "").strip()
        intro = raw_result.get("context_intro", "").strip()
        body = raw_result.get("body_commentary", "").strip()
        closing = raw_result.get("closing_statement", "").strip()

        # Combine cleanly
        full_script = f"{hook} {intro} {body} {closing}".strip()
        words = len(full_script.split())
        # Average speaking rate: ~140 words per minute (2.3 words/sec)
        est_duration = round(words / 2.3, 1)

        return CommentaryScript(
            hook=hook,
            context_intro=intro,
            body_commentary=body,
            closing_statement=closing,
            full_script=full_script,
            word_count=words,
            estimated_duration_seconds=est_duration
        )

commentary_engine = CommentaryEngine()
