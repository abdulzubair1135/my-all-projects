import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.models import Campaign, Creator, CampaignRule, SourceVideo, RightsRecord
from core.logger import logger
from integrations.campaign_connectors.base_connector import BaseCampaignConnector, DiscoveredCampaign
from integrations.campaign_connectors.marketplace_connector import MarketplaceConnector
from integrations.campaign_connectors.playwright_adapter import PlaywrightCampaignAdapter

class CampaignDiscoveryEngine:
    """
    Central discovery coordinator.
    Discovers clipping campaigns across registered connectors,
    validates uniqueness, and persists records with relational integrity.
    """

    def __init__(self):
        self.connectors: Dict[str, BaseCampaignConnector] = {
            "marketplace": MarketplaceConnector(),
            "playwright": PlaywrightCampaignAdapter()
        }

    def register_connector(self, name: str, connector: BaseCampaignConnector):
        self.connectors[name] = connector
        logger.info(f"Registered campaign connector: {name}")

    async def scan_all_sources(self, db: Optional[Session] = None) -> Dict[str, Any]:
        """
        Scan all active connectors and save discovered campaigns to database.
        """
        close_db_on_exit = False
        if db is None:
            db = SessionLocal()
            close_db_on_exit = True

        stats = {
            "scanned": 0,
            "created": 0,
            "updated": 0,
            "skipped": 0,
            "errors": 0,
            "campaign_ids": []
        }

        try:
            for platform_name, connector in self.connectors.items():
                try:
                    if not await connector.is_available():
                        logger.warning(f"Connector {platform_name} is currently unavailable.")
                        continue

                    discovered_list: List[DiscoveredCampaign] = await connector.scan_campaigns()
                    stats["scanned"] += len(discovered_list)

                    for item in discovered_list:
                        # 1. Ensure Creator exists
                        creator = db.query(Creator).filter(
                            (Creator.name == item.creator_name) | 
                            (Creator.handle == item.creator_handle)
                        ).first()

                        if not creator:
                            creator = Creator(
                                name=item.creator_name,
                                handle=item.creator_handle,
                                profile_url=item.creator_profile_url,
                                platform="youtube",
                                verified=True if item.commercial_rights_granted else False
                            )
                            db.add(creator)
                            db.flush()

                        # 2. Check if Campaign exists
                        existing_campaign = db.query(Campaign).filter(
                            Campaign.external_campaign_id == item.external_campaign_id
                        ).first()

                        if not existing_campaign:
                            campaign = Campaign(
                                creator_id=creator.id,
                                external_campaign_id=item.external_campaign_id,
                                source_platform=item.source_platform,
                                campaign_name=item.campaign_name,
                                campaign_url=item.campaign_url,
                                status=item.campaign_status,
                                deadline=item.deadline,
                                reward_per_1k_views=item.reward_per_1k_views,
                                reward_per_100k_views=item.reward_per_100k_views,
                                reward_per_1m_views=item.reward_per_1m_views,
                                max_reward=item.max_reward,
                                currency=item.currency,
                                commercial_rights_granted=item.commercial_rights_granted,
                                youtube_allowed=item.youtube_allowed,
                                minimum_requirements=item.minimum_requirements,
                                payment_conditions=item.payment_conditions,
                                content_restrictions=item.content_restrictions,
                                raw_data_json=json.dumps(item.raw_data)
                            )
                            db.add(campaign)
                            db.flush()
                            stats["created"] += 1
                            stats["campaign_ids"].append(campaign.id)

                            # 3. Add Campaign Rules if available
                            if item.minimum_requirements:
                                rule = CampaignRule(
                                    campaign_id=campaign.id,
                                    rule_type="requirements",
                                    rule_description=item.minimum_requirements,
                                    is_mandatory=True
                                )
                                db.add(rule)

                            # 4. Add Rights Evidence Record
                            rights_record = RightsRecord(
                                campaign_id=campaign.id,
                                license_type="commercial_clipping_grant" if item.commercial_rights_granted else "unverified",
                                rights_verified=item.commercial_rights_granted,
                                verification_source=f"{item.source_platform}_terms",
                                evidence_text=f"Commercial rights: {item.commercial_rights_granted}; YouTube allowed: {item.youtube_allowed}; Terms: {item.payment_conditions}",
                                evidence_url=item.campaign_url
                            )
                            db.add(rights_record)

                            # 5. Add Source Videos
                            for url in item.original_video_links:
                                source_video = SourceVideo(
                                    creator_id=creator.id,
                                    platform="youtube",
                                    title=f"{item.campaign_name} - Authorized Source Video",
                                    url=url,
                                    download_status="pending"
                                )
                                db.add(source_video)

                        else:
                            # Update existing campaign status/rewards
                            existing_campaign.reward_per_1k_views = item.reward_per_1k_views
                            existing_campaign.reward_per_100k_views = item.reward_per_100k_views
                            existing_campaign.reward_per_1m_views = item.reward_per_1m_views
                            existing_campaign.status = item.campaign_status
                            stats["updated"] += 1
                            stats["campaign_ids"].append(existing_campaign.id)

                    db.commit()
                except Exception as ex:
                    logger.error(f"Error scanning connector {platform_name}: {ex}", exc_info=True)
                    stats["errors"] += 1

            return stats
        finally:
            if close_db_on_exit:
                db.close()

discovery_engine = CampaignDiscoveryEngine()
