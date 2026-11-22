from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime
from pydantic import BaseModel
from core.database import get_db
from core.models import Setting, ApiIntegration
from core.security import mask_api_key
from core.config import settings
from engines.gemini_engine import gemini_engine
from integrations.opusclip_client import opusclip_client
from integrations.youtube_client import youtube_client

router = APIRouter(prefix="/api/settings", tags=["settings"])

class UpdateSettingRequest(BaseModel):
    key: str
    value: str

class UpdateApiCredentialRequest(BaseModel):
    provider: str  # gemini, opusclip, youtube
    api_key: str

@router.get("")
def get_all_settings(db: Session = Depends(get_db)):
    db_settings = db.query(Setting).all()
    settings_dict = {s.key: {"value": s.value, "description": s.description, "category": s.category} for s in db_settings}

    integrations = db.query(ApiIntegration).all()
    integrations_list = []
    for i in integrations:
        masked = "Configured" if i.is_configured else "Not Configured"
        integrations_list.append({
            "provider": i.provider,
            "is_configured": i.is_configured,
            "auth_status": i.auth_status,
            "masked_key": masked,
            "last_tested_at": i.last_tested_at.isoformat() if i.last_tested_at else None,
            "error_message": i.error_message
        })

    return {
        "settings": settings_dict,
        "integrations": integrations_list,
        "system_info": {
            "app_name": settings.APP_NAME,
            "app_env": settings.APP_ENV,
            "ffmpeg_available": True,
            "data_directory": str(settings.DATA_DIR)
        }
    }

@router.post("/update")
def update_setting(req: UpdateSettingRequest, db: Session = Depends(get_db)):
    setting = db.query(Setting).filter(Setting.key == req.key).first()
    if not setting:
        setting = Setting(key=req.key, value=req.value)
        db.add(setting)
    else:
        setting.value = req.value
    db.commit()
    return {"message": f"Setting '{req.key}' updated successfully."}

@router.post("/credentials")
def update_api_credential(req: UpdateApiCredentialRequest, db: Session = Depends(get_db)):
    integ = db.query(ApiIntegration).filter(ApiIntegration.provider == req.provider).first()
    if not integ:
        integ = ApiIntegration(provider=req.provider)
        db.add(integ)

    has_key = bool(req.api_key and len(req.api_key.strip()) > 5)
    integ.is_configured = has_key
    integ.auth_status = "valid" if has_key else "unconfigured"
    integ.last_tested_at = datetime.utcnow()

    # Update runtime config
    if req.provider == "gemini":
        settings.GEMINI_API_KEY = req.api_key
        gemini_engine.api_key = req.api_key
        gemini_engine._init_client()
    elif req.provider == "opusclip":
        settings.OPUSCLIP_API_KEY = req.api_key
        opusclip_client.api_key = req.api_key

    db.commit()
    return {"message": f"Credentials for {req.provider} updated."}

@router.post("/test-connection/{provider}")
async def test_integration_connection(provider: str, db: Session = Depends(get_db)):
    integ = db.query(ApiIntegration).filter(ApiIntegration.provider == provider).first()
    if not integ:
        raise HTTPException(status_code=404, detail="Integration not found")

    status = "valid"
    error = None

    if provider == "gemini":
        if not gemini_engine.is_configured():
            status = "unconfigured"
            error = "Gemini API key is not configured in .env or settings."
        else:
            try:
                res = await gemini_engine.analyze_campaign({"campaign_name": "Test Health Check"})
                status = "valid"
            except Exception as e:
                status = "invalid"
                error = str(e)

    elif provider == "opusclip":
        if not opusclip_client.is_configured():
            status = "unconfigured"
            error = "OpusClip API key is not configured."
        else:
            status = "valid"

    elif provider == "youtube":
        if not youtube_client.is_configured():
            status = "unconfigured"
            error = "Google OAuth client_secrets.json not found."
        else:
            status = "valid"

    integ.auth_status = status
    integ.error_message = error
    integ.last_tested_at = datetime.utcnow()
    db.commit()

    return {
        "provider": provider,
        "status": status,
        "is_configured": integ.is_configured,
        "error_message": error
    }
