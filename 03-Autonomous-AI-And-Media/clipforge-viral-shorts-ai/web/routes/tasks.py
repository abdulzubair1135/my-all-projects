from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from core.database import get_db
from core.models import Task, TaskLog
from core.orchestrator import orchestrator

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

class LaunchPipelineRequest(BaseModel):
    campaign_id: int

@router.get("")
def list_tasks(limit: int = 50, db: Session = Depends(get_db)):
    tasks = db.query(Task).order_by(Task.id.desc()).limit(limit).all()
    results = []
    for t in tasks:
        results.append({
            "id": t.id,
            "task_type": t.task_type,
            "target_entity_type": t.target_entity_type,
            "target_entity_id": t.target_entity_id,
            "status": t.status,
            "retry_count": t.retry_count,
            "max_retries": t.max_retries,
            "started_at": t.started_at.isoformat() if t.started_at else None,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
            "error_details": t.error_details,
            "created_at": t.created_at.isoformat() if t.created_at else None
        })
    return results

@router.get("/{task_id}/logs")
def get_task_logs(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    logs = db.query(TaskLog).filter(TaskLog.task_id == task_id).order_by(TaskLog.id.asc()).all()
    return [{
        "id": l.id,
        "log_level": l.log_level,
        "message": l.message,
        "timestamp": l.timestamp.isoformat() if l.timestamp else None
    } for l in logs]

@router.post("/run-pipeline")
async def run_autonomous_pipeline(req: LaunchPipelineRequest):
    """Trigger the complete autonomous clipping and publishing pipeline for a campaign."""
    report = await orchestrator.execute_full_pipeline_for_campaign(req.campaign_id)
    return report

@router.post("/recover")
def trigger_task_recovery(db: Session = Depends(get_db)):
    orchestrator.recover_interrupted_tasks(db=db)
    return {"message": "Recovery scan executed successfully."}
