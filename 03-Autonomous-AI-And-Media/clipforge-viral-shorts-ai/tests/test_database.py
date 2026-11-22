import pytest
from core.database import SessionLocal, init_db
from core.models import (
    User, Channel, Creator, Campaign, CampaignRule, SourceVideo,
    RightsRecord, ClipProject, Clip, ClipScore, Commentary,
    Animation, Voiceover, FinalVideo, Upload, Analytics,
    Earnings, Task, TaskLog, ApiIntegration, Setting
)
from core.security import hash_password, verify_password

def test_database_initialization():
    init_db()
    db = SessionLocal()
    assert db is not None
    db.close()

def test_user_creation_and_password_hashing():
    db = SessionLocal()
    test_user = db.query(User).filter(User.username == "test_unit_user").first()
    if test_user:
        db.delete(test_user)
        db.commit()

    hashed = hash_password("secret_12345")
    assert verify_password("secret_12345", hashed) is True
    assert verify_password("wrong_password", hashed) is False

    new_user = User(
        username="test_unit_user",
        email="test_unit@clipforge.local",
        hashed_password=hashed,
        role="creator"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    assert new_user.id is not None
    assert new_user.username == "test_unit_user"

    # Cleanup
    db.delete(new_user)
    db.commit()
    db.close()

def test_campaign_and_rules_relational_integrity():
    db = SessionLocal()
    creator = Creator(name="Apex Gamer", handle="@apexgamer", platform="youtube", verified=True)
    db.add(creator)
    db.commit()
    db.refresh(creator)

    campaign = Campaign(
        creator_id=creator.id,
        external_campaign_id="CAMP-TEST-999",
        source_platform="marketplace",
        campaign_name="Apex Season Clip Challenge",
        reward_per_1k_views=15.0,
        reward_per_100k_views=1500.0,
        reward_per_1m_views=15000.0,
        commercial_rights_granted=True,
        youtube_allowed=True
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    rule = CampaignRule(
        campaign_id=campaign.id,
        rule_type="attribution",
        rule_description="Must include original video link in description",
        is_mandatory=True
    )
    db.add(rule)
    db.commit()

    # Query
    queried_campaign = db.query(Campaign).filter(Campaign.external_campaign_id == "CAMP-TEST-999").first()
    assert queried_campaign is not None
    assert len(queried_campaign.rules) == 1
    assert queried_campaign.rules[0].rule_type == "attribution"
    assert queried_campaign.creator.name == "Apex Gamer"

    # Cleanup cascade
    db.delete(queried_campaign)
    db.delete(creator)
    db.commit()
    db.close()

def test_task_state_transitions():
    db = SessionLocal()
    task = Task(
        task_type="clip_analysis",
        target_entity_type="clip",
        target_entity_id=1,
        status="PENDING"
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    assert task.status == "PENDING"
    task.status = "RUNNING"
    log = TaskLog(task_id=task.id, log_level="INFO", message="Started processing clip")
    db.add(log)
    db.commit()

    db.refresh(task)
    assert task.status == "RUNNING"
    assert len(task.logs) == 1

    # Cleanup
    db.delete(task)
    db.commit()
    db.close()
