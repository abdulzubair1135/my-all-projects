from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from datetime import datetime

class DiscoveredCampaign(BaseModel):
    external_campaign_id: str
    source_platform: str
    campaign_name: str
    campaign_url: Optional[str] = None
    creator_name: str
    creator_handle: Optional[str] = None
    creator_profile_url: Optional[str] = None
    original_video_links: List[str] = []
    reward_per_1k_views: float = 0.0
    reward_per_100k_views: float = 0.0
    reward_per_1m_views: float = 0.0
    max_reward: Optional[float] = None
    currency: str = "USD"
    deadline: Optional[datetime] = None
    eligible_platforms: List[str] = ["youtube", "tiktok", "instagram"]
    minimum_requirements: Optional[str] = None
    payment_conditions: Optional[str] = None
    commercial_rights_granted: bool = False
    youtube_allowed: bool = True
    content_restrictions: Optional[str] = None
    campaign_status: str = "active"
    raw_data: Dict[str, Any] = {}

class BaseCampaignConnector(ABC):
    """Abstract Base Class for Campaign Discovery Connectors."""

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Unique identifier for this campaign platform."""
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        """Check if connector API / service is accessible."""
        pass

    @abstractmethod
    async def scan_campaigns(self, limit: int = 50) -> List[DiscoveredCampaign]:
        """Discover and return available clipping campaigns."""
        pass

    @abstractmethod
    async def get_campaign_details(self, external_campaign_id: str) -> Optional[DiscoveredCampaign]:
        """Fetch full details, terms, and guidelines for a single campaign."""
        pass
