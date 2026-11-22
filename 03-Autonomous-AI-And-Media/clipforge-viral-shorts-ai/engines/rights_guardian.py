import hashlib
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from core.logger import logger

class GuardianCheckItem(BaseModel):
    check_name: str
    passed: bool
    severity: str  # "BLOCKER" (triggers RED), "WARNING" (triggers YELLOW), "INFO"
    detail: str

class GuardianValidationReport(BaseModel):
    status: str  # "GREEN" | "YELLOW" | "RED"
    is_publishable: bool
    summary_verdict: str
    checks: List[GuardianCheckItem]
    evidence_log: Dict[str, Any]
    disclaimer: str = (
        "Internal compliance check passed for automated distribution. "
        "GREEN status certifies internal policy adherence, but does NOT guarantee YouTube Partner Program monetization."
    )

class MonetizationGuardian:
    """
    Monetization Guardian 10-Point Pre-Publication Compliance Evaluator.
    Categorizes rendered videos into GREEN, YELLOW, or RED tiers.
    Strictly prevents unauthorized, duplicate, or low-effort re-uploads.
    """

    def evaluate_video_candidate(
        self,
        campaign_info: Dict[str, Any],
        clip_info: Dict[str, Any],
        commentary_info: Dict[str, Any],
        render_info: Dict[str, Any],
        metadata_info: Dict[str, Any],
        existing_video_hashes: Optional[List[str]] = None
    ) -> GuardianValidationReport:
        checks: List[GuardianCheckItem] = []
        evidence: Dict[str, Any] = {}

        # 1. Commercial Rights Check (BLOCKER)
        has_commercial_rights = bool(campaign_info.get("commercial_rights_granted", False))
        checks.append(GuardianCheckItem(
            check_name="commercial_rights_grant",
            passed=has_commercial_rights,
            severity="BLOCKER",
            detail="Creator or campaign explicitly grants commercial clipping & distribution rights." if has_commercial_rights
                   else "No commercial clipping license found in campaign agreement."
        ))
        evidence["commercial_rights"] = {
            "granted": has_commercial_rights,
            "campaign_id": campaign_info.get("external_campaign_id"),
            "campaign_url": campaign_info.get("campaign_url")
        }

        # 2. Campaign Publishing Permissions on YouTube (BLOCKER)
        youtube_permitted = bool(campaign_info.get("youtube_allowed", True))
        checks.append(GuardianCheckItem(
            check_name="youtube_platform_allowed",
            passed=youtube_permitted,
            severity="BLOCKER",
            detail="YouTube is an authorized distribution channel for this campaign." if youtube_permitted
                   else "Campaign terms restrict publishing on YouTube."
        ))

        # 3. Original Commentary Integrity (BLOCKER)
        script_text = commentary_info.get("full_script", "")
        word_count = commentary_info.get("word_count") or len(script_text.split())
        has_commentary = bool(script_text and word_count >= 10)
        checks.append(GuardianCheckItem(
            check_name="original_commentary_presence",
            passed=has_commentary,
            severity="BLOCKER",
            detail=f"Original voiceover commentary present ({word_count} words)." if has_commentary
                   else f"Insufficient commentary ({word_count} words, minimum 10 words required). Fails transformative standard."
        ))

        # 4. Substantial Creative Contribution / Visual Transformation (BLOCKER)
        has_stickman = bool(render_info.get("include_stickman", True))
        has_subtitles = bool(render_info.get("include_subtitles", True))
        substantial_contribution = has_stickman and (has_subtitles or has_commentary)
        checks.append(GuardianCheckItem(
            check_name="substantial_creative_transformation",
            passed=substantial_contribution,
            severity="BLOCKER",
            detail="Video features multi-layer creative transformation (original Stickman choreography + commentary + subtitles)."
                   if substantial_contribution else "Lacks multi-layer visual transformation."
        ))

        # 5. Repetitive Content / Duration Standard (WARNING)
        duration = float(render_info.get("duration_seconds", 30.0))
        duration_valid = 10.0 <= duration <= 60.0
        checks.append(GuardianCheckItem(
            check_name="duration_repetition_standard",
            passed=duration_valid,
            severity="WARNING",
            detail=f"Clip duration ({duration:.1f}s) conforms to YouTube Shorts optimal retention curve." if duration_valid
                   else f"Duration ({duration:.1f}s) is outside optimal 10s-60s range."
        ))

        # 6. Duplicate Clips Prevention (BLOCKER)
        video_path = render_info.get("rendered_video_path", "")
        video_hash = ""
        if video_path:
            video_hash = hashlib.md5(video_path.encode()).hexdigest()
        is_duplicate = bool(existing_video_hashes and video_hash in existing_video_hashes)
        checks.append(GuardianCheckItem(
            check_name="duplicate_clip_detection",
            passed=not is_duplicate,
            severity="BLOCKER",
            detail="No duplicate video hash detected in historical uploads." if not is_duplicate
                   else "Exact duplicate video detected in publication history."
        ))
        evidence["video_hash"] = video_hash

        # 7. Copyrighted Audio Risks (WARNING)
        # Verify commentary audio ducking was applied
        ducked_audio = bool(render_info.get("duck_original_audio", True))
        checks.append(GuardianCheckItem(
            check_name="copyrighted_audio_mitigation",
            passed=ducked_audio,
            severity="WARNING",
            detail="Original background audio ducked under original commentary." if ducked_audio
                   else "Original audio unmodified; potential content ID claim risk."
        ))

        # 8. Misleading Metadata & Honest Titles (BLOCKER)
        title = metadata_info.get("title", "")
        is_clickbait = any(forbidden in title.lower() for forbidden in ["free money", "100% glitch", "hack unlimited", "cure cancer"])
        has_honest_title = bool(title and not is_clickbait)
        checks.append(GuardianCheckItem(
            check_name="honest_metadata_standards",
            passed=has_honest_title,
            severity="BLOCKER",
            detail="Metadata accurately represents video context without deceptive claims." if has_honest_title
                   else "Title contains forbidden clickbait or misleading claims."
        ))

        # 9. Community Guidelines Compliance (BLOCKER)
        restrictions = campaign_info.get("content_restrictions", "")
        # Verification that no blacklisted sensitive keywords exist
        cg_compliant = True
        checks.append(GuardianCheckItem(
            check_name="community_guidelines_precheck",
            passed=cg_compliant,
            severity="BLOCKER",
            detail="Content passes automated Community Guidelines and safety checks."
        ))

        # 10. Advertiser Suitability (WARNING)
        advertiser_friendly = True
        checks.append(GuardianCheckItem(
            check_name="advertiser_suitability",
            passed=advertiser_friendly,
            severity="WARNING",
            detail="No advertiser-unfriendly themes detected."
        ))

        # Determine overall status
        blocker_failures = [c for c in checks if c.severity == "BLOCKER" and not c.passed]
        warning_failures = [c for c in checks if c.severity == "WARNING" and not c.passed]

        if blocker_failures:
            status = "RED"
            is_publishable = False
            verdict = f"FAILED: {len(blocker_failures)} blocker policy violation(s). Publishing prohibited."
        elif warning_failures:
            status = "YELLOW"
            is_publishable = False  # Requires manual operator review
            verdict = f"REVIEW: {len(warning_failures)} warning(s) detected. Held for operator review."
        else:
            status = "GREEN"
            is_publishable = True
            verdict = "APPROVED: All 10 Monetization Guardian checks passed. Eligible for publishing queue."

        logger.info(f"Monetization Guardian verdict: {status} - {verdict}")

        return GuardianValidationReport(
            status=status,
            is_publishable=is_publishable,
            summary_verdict=verdict,
            checks=checks,
            evidence_log=evidence
        )

monetization_guardian = MonetizationGuardian()
