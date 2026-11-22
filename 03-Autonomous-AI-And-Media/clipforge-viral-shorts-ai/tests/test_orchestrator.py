import pytest
from core.database import SessionLocal
from core.models import Task, Campaign, Creator
from core.orchestrator import orchestrator
from engines.discovery import discovery_engine

def test_task_recovery_logic():
    db = SessionLocal()
    # Create an artificially interrupted task
    hung_task = Task(
        task_type="video_render_job",
        status="RUNNING",
        retry_count=0
    )
    db.add(hung_task)
    db.commit()
    db.refresh(hung_task)

    # Run crash recovery
    orchestrator.recover_interrupted_tasks(db=db)
    db.refresh(hung_task)

    assert hung_task.status == "PENDING"
    assert hung_task.retry_count == 1
    assert len(hung_task.logs) >= 1

    # Cleanup
    db.delete(hung_task)
    db.commit()
    db.close()

@pytest.mark.asyncio
async def test_full_pipeline_execution():
    db = SessionLocal()
    # Run scan to ensure campaigns exist
    await discovery_engine.scan_all_sources(db=db)

    # Pick an eligible campaign
    eligible_campaign = db.query(Campaign).filter(Campaign.commercial_rights_granted == True).first()
    assert eligible_campaign is not None

    report = await orchestrator.execute_full_pipeline_for_campaign(eligible_campaign.id)
    assert report["status"] in ("COMPLETED", "BLOCKED")
    assert "CAMPAIGN_EVALUATION" in report["stages_completed"]
    assert "STICKMAN_ANIMATION" in report["stages_completed"]
    assert "VOICE_GENERATION" in report["stages_completed"]
    assert "MONETIZATION_GUARDIAN" in report["stages_completed"]
    db.close()
