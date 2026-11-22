import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="allow")

    APP_NAME: str = "ClipForge AI"
    APP_ENV: str = "development"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DEBUG: bool = True
    SECRET_KEY: str = "clipforge-production-secure-key-2026"

    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'data' / 'clipforge.db'}"

    # Storage paths
    DATA_DIR: Path = BASE_DIR / "data"
    DOWNLOADS_DIR: Path = BASE_DIR / "data" / "downloads"
    OUTPUTS_DIR: Path = BASE_DIR / "data" / "outputs"
    LOGS_DIR: Path = BASE_DIR / "data" / "logs"
    ASSETS_DIR: Path = BASE_DIR / "assets"
    STICKMAN_ASSETS_DIR: Path = BASE_DIR / "assets" / "stickman"

    # Google Gemini AI
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    # OpusClip
    OPUSCLIP_API_KEY: str = ""
    OPUSCLIP_API_BASE_URL: str = "https://api.opus.pro/v1"

    # YouTube Publishing
    YOUTUBE_CLIENT_SECRETS_FILE: Path = BASE_DIR / "client_secrets.json"
    YOUTUBE_TOKEN_FILE: Path = BASE_DIR / "data" / "youtube_token.json"
    YOUTUBE_DEFAULT_PRIVACY: str = "public"
    DAILY_PUBLISH_LIMIT: int = 5

    # Voice & Subtitles
    VOICE_DEFAULT_PROFILE: str = "en-US-BrianNeural"
    VOICE_DEFAULT_SPEED: float = 1.10

    # Video rendering
    DEFAULT_VIDEO_WIDTH: int = 1080
    DEFAULT_VIDEO_HEIGHT: int = 1920
    DEFAULT_ASPECT_RATIO: str = "9:16"
    FFMPEG_BINARY: str = "ffmpeg"

    # Scheduling
    SCAN_CAMPAIGNS_INTERVAL_MINUTES: int = 120
    SYNC_ANALYTICS_INTERVAL_MINUTES: int = 1440
    HEALTH_CHECK_INTERVAL_MINUTES: int = 5

    def init_directories(self):
        """Ensure all required runtime directories exist."""
        for path in [
            self.DATA_DIR,
            self.DOWNLOADS_DIR,
            self.OUTPUTS_DIR,
            self.LOGS_DIR,
            self.ASSETS_DIR,
            self.STICKMAN_ASSETS_DIR
        ]:
            path.mkdir(parents=True, exist_ok=True)

settings = Settings()
settings.init_directories()
