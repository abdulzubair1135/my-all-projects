import os
import json
import httpx
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel
from core.config import settings
from core.logger import logger

class YouTubeUploadMetadata(BaseModel):
    title: str
    description: str
    tags: List[str] = []
    category_id: str = "22"  # People & Blogs / Entertainment
    privacy_status: str = "public"  # "public", "private", "unlisted"
    made_for_kids: bool = False
    scheduled_publish_time: Optional[datetime] = None

class YouTubePublishResult(BaseModel):
    video_id: Optional[str] = None
    status: str  # "published", "scheduled", "failed", "unconfigured"
    view_url: Optional[str] = None
    error_message: Optional[str] = None

class YouTubeClient:
    """
    Google OAuth 2.0 & YouTube Data API v3 Client.
    Supports resumable video uploads, metadata management, and analytics queries.
    """

    SCOPES = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.readonly",
        "https://www.googleapis.com/auth/yt-analytics.readonly"
    ]

    def __init__(
        self,
        client_secrets_file: Optional[Path] = None,
        token_file: Optional[Path] = None
    ):
        self.client_secrets_file = client_secrets_file or settings.YOUTUBE_CLIENT_SECRETS_FILE
        self.token_file = token_file or settings.YOUTUBE_TOKEN_FILE
        self._service = None

    def is_configured(self) -> bool:
        """Check if OAuth client secrets or active token file exists."""
        return self.client_secrets_file.exists() or self.token_file.exists()

    def get_auth_url(self) -> Optional[str]:
        """Generate Google OAuth 2.0 authorization URL for user consent."""
        if not self.client_secrets_file.exists():
            logger.warning(f"YouTube client secrets file not found at {self.client_secrets_file}")
            return None

        try:
            from google_auth_oauthlib.flow import InstalledAppFlow
            flow = InstalledAppFlow.from_client_secrets_file(
                str(self.client_secrets_file),
                scopes=self.SCOPES
            )
            flow.redirect_uri = f"http://localhost:{settings.PORT}/api/publishing/oauth/callback"
            auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline")
            return auth_url
        except Exception as e:
            logger.error(f"Error generating OAuth URL: {e}")
            return None

    def get_authenticated_service(self):
        """Build Google API YouTube service with automatic token refresh."""
        if not self.is_configured():
            return None

        try:
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
            from google.auth.transport.requests import Request

            creds = None
            if self.token_file.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_file), self.SCOPES)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                    with open(self.token_file, "w") as token:
                        token.write(creds.to_json())
                else:
                    return None

            return build("youtube", "v3", credentials=creds)
        except Exception as e:
            logger.error(f"Error authenticating YouTube service: {e}")
            return None

    async def get_channel_profile(self) -> Optional[Dict[str, Any]]:
        """Fetch authenticated channel information."""
        service = self.get_authenticated_service()
        if not service:
            return None

        try:
            request = service.channels().list(
                part="snippet,statistics,contentDetails",
                mine=True
            )
            response = request.execute()
            items = response.get("items", [])
            if items:
                ch = items[0]
                return {
                    "channel_id": ch.get("id"),
                    "title": ch["snippet"]["title"],
                    "description": ch["snippet"]["description"],
                    "subscriber_count": int(ch["statistics"].get("subscriberCount", 0)),
                    "video_count": int(ch["statistics"].get("videoCount", 0)),
                    "thumbnail_url": ch["snippet"]["thumbnails"]["default"]["url"]
                }
        except Exception as e:
            logger.error(f"Failed to fetch channel profile: {e}")
        return None

    async def upload_video(
        self,
        video_path: Path,
        metadata: YouTubeUploadMetadata,
        thumbnail_path: Optional[Path] = None
    ) -> YouTubePublishResult:
        """
        Upload video to YouTube using resumable chunked upload.
        """
        if not self.is_configured():
            return YouTubePublishResult(
                status="unconfigured",
                error_message="YouTube OAuth client is not configured. Provide client_secrets.json in Settings."
            )

        service = self.get_authenticated_service()
        if not service:
            return YouTubePublishResult(
                status="unconfigured",
                error_message="Active YouTube OAuth session not found. Please authenticate channel in Settings."
            )

        try:
            from googleapiclient.http import MediaFileUpload

            body = {
                "snippet": {
                    "title": metadata.title[:100],
                    "description": metadata.description,
                    "tags": metadata.tags,
                    "categoryId": metadata.category_id
                },
                "status": {
                    "privacyStatus": metadata.privacy_status,
                    "selfDeclaredMadeForKids": metadata.made_for_kids
                }
            }

            if metadata.scheduled_publish_time:
                body["status"]["privacyStatus"] = "private"
                body["status"]["publishAt"] = metadata.scheduled_publish_time.isoformat() + "Z"

            media = MediaFileUpload(
                str(video_path),
                chunksize=1024 * 1024 * 5,  # 5MB chunks
                resumable=True
            )

            request = service.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )

            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    logger.info(f"YouTube upload progress: {int(status.progress() * 100)}%")

            video_id = response.get("id")
            logger.info(f"YouTube upload completed! Video ID: {video_id}")

            # Upload thumbnail if available
            if thumbnail_path and thumbnail_path.exists() and video_id:
                try:
                    thumb_media = MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")
                    service.thumbnails().set(videoId=video_id, media_body=thumb_media).execute()
                    logger.info(f"Uploaded thumbnail for video {video_id}")
                except Exception as th_err:
                    logger.warning(f"Thumbnail upload failed: {th_err}")

            return YouTubePublishResult(
                video_id=video_id,
                status="published" if not metadata.scheduled_publish_time else "scheduled",
                view_url=f"https://www.youtube.com/watch?v={video_id}"
            )

        except Exception as e:
            logger.error(f"Error during YouTube upload: {e}")
            return YouTubePublishResult(status="failed", error_message=str(e))

youtube_client = YouTubeClient()
