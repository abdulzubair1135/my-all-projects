from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from core.logger import logger
from engines.gemini_engine import gemini_engine

class CampaignEvaluationResult(BaseModel):
    campaign_id: str
    eligibility: str  # "eligible" | "ineligible"
    campaign_score: float = Field(..., ge=0, le=100)
    payment_potential_score: float = Field(..., ge=0, le=100)
    content_potential_score: float = Field(..., ge=0, le=100)
    deadline_feasibility_score: float = Field(..., ge=0, le=100)
    rights_verified: bool
    youtube_allowed: bool
    recommendation: str  # "select" | "reject"
    reason: str
    mandatory_checks_passed: bool
    detailed_metrics: Dict[str, float] = {}

class CampaignEvaluatorEngine:
    """
    Evaluates creator campaigns against financial, editorial, and legal requirements.
    Enforces mandatory gates and configurable weighted scoring.
    """

    def __init__(
        self,
        weight_payment: float = 0.30,
        weight_content: float = 0.20,
        weight_deadline: float = 0.15,
        weight_rights: float = 0.15,
        weight_audience: float = 0.10,
        weight_reliability: float = 0.10,
        min_select_threshold: float = 70.0
    ):
        self.weights = {
            "payment": weight_payment,
            "content": weight_content,
            "deadline": weight_deadline,
            "rights": weight_rights,
            "audience": weight_audience,
            "reliability": weight_reliability
        }
        self.min_select_threshold = min_select_threshold

    def evaluate_mandatory_conditions(self, campaign_data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Check all 6 mandatory eligibility conditions.
        Returns (passed, list_of_violations).
        """
        violations = []

        # 1. Commercial clipping rights verified
        if not campaign_data.get("commercial_rights_granted", False):
            violations.append("Commercial clipping rights are not explicitly granted by creator/campaign.")

        # 2. YouTube publishing allowed
        if not campaign_data.get("youtube_allowed", True):
            violations.append("YouTube platform publishing is not permitted under campaign terms.")

        # 3. Campaign must be active
        status = str(campaign_data.get("status", "active")).lower()
        if status not in ["active", "open"]:
            violations.append(f"Campaign is not active (current status: {status}).")

        # 4. Source video accessible
        source_videos = campaign_data.get("original_video_links", [])
        if not source_videos and not campaign_data.get("source_videos"):
            violations.append("No authorized source video links provided.")

        # 5. Campaign restrictions understood
        # Must have requirements/restrictions field present
        if not campaign_data.get("minimum_requirements") and not campaign_data.get("content_restrictions"):
            violations.append("Campaign requirements or content restrictions are undefined.")

        # 6. Payment conditions available
        if not campaign_data.get("payment_conditions"):
            violations.append("Payment conditions and payout structure are missing.")

        passed = len(violations) == 0
        return passed, violations

    async def evaluate_campaign(self, campaign_data: Dict[str, Any]) -> CampaignEvaluationResult:
        """
        Full evaluation pipeline combining mandatory rule enforcement and Gemini AI intelligence.
        """
        camp_id = str(campaign_data.get("external_campaign_id", campaign_data.get("id", "unknown")))
        logger.info(f"Evaluating campaign {camp_id} ({campaign_data.get('campaign_name')})...")

        # Step 1: Check mandatory conditions
        mandatory_passed, violations = self.evaluate_mandatory_conditions(campaign_data)

        if not mandatory_passed:
            reason = "Mandatory condition check failed: " + "; ".join(violations)
            logger.warning(f"Campaign {camp_id} rejected: {reason}")
            return CampaignEvaluationResult(
                campaign_id=camp_id,
                eligibility="ineligible",
                campaign_score=0.0,
                payment_potential_score=0.0,
                content_potential_score=0.0,
                deadline_feasibility_score=0.0,
                rights_verified=bool(campaign_data.get("commercial_rights_granted")),
                youtube_allowed=bool(campaign_data.get("youtube_allowed")),
                recommendation="reject",
                reason=reason,
                mandatory_checks_passed=False,
                detailed_metrics={"violations_count": len(violations)}
            )

        # Step 2: Gemini AI Analysis
        ai_analysis = await gemini_engine.analyze_campaign(campaign_data)

        # Step 3: Calculate Weighted Score
        reward_1k = float(campaign_data.get("reward_per_1k_views", 0.0))
        payment_score = min(100.0, reward_1k * 8.0)  # $12.50/1k = 100
        content_score = float(ai_analysis.get("content_potential_score", 80.0))
        deadline_score = float(ai_analysis.get("deadline_feasibility_score", 85.0))
        rights_score = 100.0  # Already passed mandatory
        audience_score = 80.0
        reliability_score = 85.0

        composite_score = (
            (payment_score * self.weights["payment"]) +
            (content_score * self.weights["content"]) +
            (deadline_score * self.weights["deadline"]) +
            (rights_score * self.weights["rights"]) +
            (audience_score * self.weights["audience"]) +
            (reliability_score * self.weights["reliability"])
        )

        composite_score = round(min(100.0, max(0.0, composite_score)), 1)
        recommendation = "select" if composite_score >= self.min_select_threshold else "reject"

        return CampaignEvaluationResult(
            campaign_id=camp_id,
            eligibility="eligible",
            campaign_score=composite_score,
            payment_potential_score=payment_score,
            content_potential_score=content_score,
            deadline_feasibility_score=deadline_score,
            rights_verified=True,
            youtube_allowed=True,
            recommendation=recommendation,
            reason=ai_analysis.get("reason", f"Campaign meets all criteria with a high score of {composite_score}/100."),
            mandatory_checks_passed=True,
            detailed_metrics={
                "payment_score": payment_score,
                "content_score": content_score,
                "deadline_score": deadline_score,
                "rights_score": rights_score,
                "audience_score": audience_score,
                "reliability_score": reliability_score
            }
        )

campaign_evaluator = CampaignEvaluatorEngine()
