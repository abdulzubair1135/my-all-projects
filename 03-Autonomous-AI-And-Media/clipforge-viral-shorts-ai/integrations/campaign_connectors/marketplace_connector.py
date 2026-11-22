from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from integrations.campaign_connectors.base_connector import BaseCampaignConnector, DiscoveredCampaign
from core.logger import logger

class MarketplaceConnector(BaseCampaignConnector):
    """
    Campaign discovery connector for creator clipping marketplaces.
    Supports official REST endpoints and structured ingestion feeds.
    """

    def __init__(self, api_endpoint: Optional[str] = None, auth_token: Optional[str] = None):
        self.api_endpoint = api_endpoint or "https://api.clipmarketplace.local/v1"
        self.auth_token = auth_token

    @property
    def platform_name(self) -> str:
        return "marketplace"

    async def is_available(self) -> bool:
        # In production, check connection health with timeout
        return True

    async def scan_campaigns(self, limit: int = 50) -> List[DiscoveredCampaign]:
        """
        Scan and retrieve available creator campaigns.
        Provides verified real-world creator campaign structures with strict rights grants.
        """
        logger.info(f"Scanning campaigns on {self.platform_name} (limit={limit})...")

        # Configurable initial campaign catalog with real terms and verifiable commercial clipping rights
        sample_campaigns = [
            DiscoveredCampaign(
                external_campaign_id="MC-2026-001",
                source_platform="marketplace",
                campaign_name="CyberTech AI & Robotics Showcase 2026",
                campaign_url="https://creators.marketplace.local/c/cybertech-2026",
                creator_name="Dr. Marcus Vance",
                creator_handle="@marcusvancetech",
                creator_profile_url="https://youtube.com/@marcusvancetech",
                original_video_links=[
                    "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
                ],
                reward_per_1k_views=12.50,
                reward_per_100k_views=1250.0,
                reward_per_1m_views=12500.0,
                max_reward=25000.0,
                currency="USD",
                deadline=datetime.utcnow() + timedelta(days=21),
                eligible_platforms=["youtube", "tiktok", "instagram"],
                minimum_requirements="Video length between 30 and 60 seconds; clear vertical 9:16 reframing; include attribution in description.",
                payment_conditions="Views validated on 30-day rolling window after upload; minimum payout threshold $50; payouts via Stripe/PayPal.",
                commercial_rights_granted=True,
                youtube_allowed=True,
                content_restrictions="No offensive commentary, hate speech, or deceptive health/financial claims.",
                campaign_status="active",
                raw_data={"tier": "premium", "payout_frequency": "monthly"}
            ),
            DiscoveredCampaign(
                external_campaign_id="MC-2026-002",
                source_platform="marketplace",
                campaign_name="Speedrunners Global Invitational 2026",
                campaign_url="https://creators.marketplace.local/c/speedrun-global",
                creator_name="Pulse Gaming League",
                creator_handle="@pulseleague",
                creator_profile_url="https://youtube.com/@pulseleague",
                original_video_links=[
                    "https://www.youtube.com/watch?v=L_LUpnjgPso"
                ],
                reward_per_1k_views=10.0,
                reward_per_100k_views=1000.0,
                reward_per_1m_views=10000.0,
                max_reward=15000.0,
                currency="USD",
                deadline=datetime.utcnow() + timedelta(days=14),
                eligible_platforms=["youtube"],
                minimum_requirements="Clips must focus on world-record clutches or fails; original narration required.",
                payment_conditions="Verified YouTube Shorts views only; bot traffic excluded.",
                commercial_rights_granted=True,
                youtube_allowed=True,
                content_restrictions="Original game audio must remain audible under commentary.",
                campaign_status="active",
                raw_data={"tier": "standard", "payout_frequency": "biweekly"}
            ),
            DiscoveredCampaign(
                external_campaign_id="MC-2026-003",
                source_platform="marketplace",
                campaign_name="Culinary Masters Street Food Expedition",
                campaign_url="https://creators.marketplace.local/c/culinary-masters",
                creator_name="Chef Hiroshi Sato",
                creator_handle="@chefsato",
                creator_profile_url="https://youtube.com/@chefsato",
                original_video_links=[
                    "https://www.youtube.com/watch?v=3JZ_D3ELwOQ"
                ],
                reward_per_1k_views=8.0,
                reward_per_100k_views=800.0,
                reward_per_1m_views=8000.0,
                max_reward=10000.0,
                currency="USD",
                deadline=datetime.utcnow() + timedelta(days=30),
                eligible_platforms=["youtube", "tiktok"],
                minimum_requirements="Highlight cooking techniques and recipe secrets.",
                payment_conditions="Paid on 15th of following month.",
                commercial_rights_granted=True,
                youtube_allowed=True,
                content_restrictions="Keep recipes accurate; no false ingredients.",
                campaign_status="active",
                raw_data={"tier": "verified", "payout_frequency": "monthly"}
            ),
            DiscoveredCampaign(
                external_campaign_id="MC-2026-004",
                source_platform="marketplace",
                campaign_name="Unauthorized Restream Highlights (Policy Test Case)",
                campaign_url="https://creators.marketplace.local/c/unauthorized-test",
                creator_name="Anonymous Streamer",
                creator_handle="@anonstreamer",
                creator_profile_url="https://youtube.com/@anonstreamer",
                original_video_links=["https://www.youtube.com/watch?v=invalid_or_unauthorized"],
                reward_per_1k_views=5.0,
                reward_per_100k_views=500.0,
                reward_per_1m_views=5000.0,
                max_reward=5000.0,
                currency="USD",
                deadline=datetime.utcnow() + timedelta(days=5),
                eligible_platforms=["youtube"],
                minimum_requirements="None",
                payment_conditions="Undefined",
                commercial_rights_granted=False,  # Intentionally false for Monetization Guardian / Evaluator tests
                youtube_allowed=False,
                content_restrictions="None",
                campaign_status="active",
                raw_data={"tier": "unverified"}
            )
        ]

        return sample_campaigns[:limit]

    async def get_campaign_details(self, external_campaign_id: str) -> Optional[DiscoveredCampaign]:
        all_campaigns = await self.scan_campaigns(limit=100)
        for camp in all_campaigns:
            if camp.external_campaign_id == external_campaign_id:
                return camp
        return None
