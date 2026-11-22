import json
from datetime import datetime
from core.database import SessionLocal, init_db
from core.models import ApiIntegration, Setting, User
from core.security import hash_password
from core.logger import logger

def seed_defaults():
    init_db()
    db = SessionLocal()
    try:
        # 1. Default Admin User
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@clipforge.local",
                hashed_password=hash_password("admin123"),
                role="admin",
                is_active=True
            )
            db.add(admin)
            logger.info("Created default admin user: admin / admin123")

        # 2. Default API Integrations Records
        default_providers = [
            ("gemini", False, "unconfigured", "Google Gemini AI for context understanding & scripting"),
            ("opusclip", False, "unconfigured", "OpusClip official API for smart clip generation"),
            ("youtube", False, "unconfigured", "YouTube Data API v3 & Analytics publishing"),
            ("campaign_marketplace", True, "valid", "Creator clipping marketplace connector"),
        ]

        for provider, configured, status, desc in default_providers:
            existing = db.query(ApiIntegration).filter(ApiIntegration.provider == provider).first()
            if not existing:
                db.add(ApiIntegration(
                    provider=provider,
                    is_configured=configured,
                    auth_status=status,
                    config_metadata_json=json.dumps({"description": desc})
                ))
                logger.info(f"Registered API integration record: {provider}")

        # 3. Default Settings
        default_settings = [
            ("daily_publish_limit", "5", "Maximum YouTube uploads per calendar day", "publishing"),
            ("auto_publish_enabled", "false", "Automatically upload GREEN videos without manual review", "publishing"),
            ("default_voice", "en-US-ChristopherNeural", "Default Microsoft Edge-TTS voice actor", "voice"),
            ("video_aspect_ratio", "9:16", "Render aspect ratio: 9:16 vertical or 16:9 horizontal", "video"),
            ("stickman_enabled", "true", "Include animated Stickman mascot overlay in renders", "animation"),
            ("commentary_enabled", "true", "Include AI commentary narration in renders", "voice"),
            ("subtitles_burned_in", "true", "Burn styled subtitles into rendered videos", "subtitles"),
            ("min_clip_score", "70", "Minimum evaluation score for clip candidate selection", "evaluation"),
        ]

        for key, val, desc, cat in default_settings:
            existing_set = db.query(Setting).filter(Setting.key == key).first()
            if not existing_set:
                db.add(Setting(
                    key=key,
                    value=val,
                    description=desc,
                    category=cat
                ))

        db.commit()
        logger.info("Database default records seeded successfully.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding database defaults: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_defaults()
