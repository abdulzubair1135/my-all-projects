from fastapi import APIRouter
from typing import List, Dict, Any
from pathlib import Path
from core.config import settings

router = APIRouter(prefix="/api/logs", tags=["logs"])

@router.get("")
def read_system_logs(lines: int = 150):
    """Retrieve tail of system rotating log file."""
    log_file = settings.LOGS_DIR / "clipforge.log"
    if not log_file.exists():
        return {"logs": ["No logs recorded yet."]}

    try:
        content = log_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        tail = content[-lines:]
        return {"logs": tail}
    except Exception as e:
        return {"logs": [f"Error reading logs: {e}"]}

@router.get("/errors")
def read_error_logs(lines: int = 100):
    """Retrieve tail of error log file."""
    error_file = settings.LOGS_DIR / "errors.log"
    if not error_file.exists():
        return {"errors": ["No critical errors recorded."]}

    try:
        content = error_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        tail = content[-lines:]
        return {"errors": tail}
    except Exception as e:
        return {"errors": [f"Error reading errors log: {e}"]}
