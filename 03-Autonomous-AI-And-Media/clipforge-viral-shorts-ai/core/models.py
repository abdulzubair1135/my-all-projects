from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="admin")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    channels = relationship("Channel", back_populates="user", cascade="all, delete-orphan")


class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    youtube_channel_id = Column(String(100), unique=True, index=True)
    channel_title = Column(String(255), nullable=False)
    channel_description = Column(Text, nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    subscriber_count = Column(Integer, default=0)
    video_count = Column(Integer, default=0)
    oauth_credentials_json = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="channels")
    uploads = relationship("Upload", back_populates="channel", cascade="all, delete-orphan")


class Creator(Base):
    __tablename__ = "creators"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    platform = Column(String(50), default="youtube")
    profile_url = Column(String(500), nullable=True)
    handle = Column(String(100), nullable=True, index=True)
    avatar_url = Column(String(500), nullable=True)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    campaigns = relationship("Campaign", back_populates="creator")
    source_videos = relationship("SourceVideo", back_populates="creator")


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    creator_id = Column(Integer, ForeignKey("creators.id", ondelete="SET NULL"), nullable=True)
    external_campaign_id = Column(String(100), unique=True, index=True)
    source_platform = Column(String(100), nullable=False)
    campaign_name = Column(String(255), nullable=False, index=True)
    campaign_url = Column(String(500), nullable=True)
    status = Column(String(50), default="active", index=True)  # active, paused, expired, completed
    deadline = Column(DateTime, nullable=True)
    reward_per_1k_views = Column(Float, default=0.0)
    reward_per_100k_views = Column(Float, default=0.0)
    reward_per_1m_views = Column(Float, default=0.0)
    max_reward = Column(Float, nullable=True)
    currency = Column(String(10), default="USD")
    commercial_rights_granted = Column(Boolean, default=False)
    youtube_allowed = Column(Boolean, default=True)
    minimum_requirements = Column(Text, nullable=True)
    payment_conditions = Column(Text, nullable=True)
    content_restrictions = Column(Text, nullable=True)
    raw_data_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    creator = relationship("Creator", back_populates="campaigns")
    rules = relationship("CampaignRule", back_populates="campaign", cascade="all, delete-orphan")
    rights_records = relationship("RightsRecord", back_populates="campaign", cascade="all, delete-orphan")
    clip_projects = relationship("ClipProject", back_populates="campaign", cascade="all, delete-orphan")
    earnings = relationship("Earnings", back_populates="campaign", cascade="all, delete-orphan")


class CampaignRule(Base):
    __tablename__ = "campaign_rules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    rule_type = Column(String(100), nullable=False)  # duration, watermark, attribution, hashtag, sound
    rule_description = Column(Text, nullable=False)
    is_mandatory = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="rules")


class SourceVideo(Base):
    __tablename__ = "source_videos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    creator_id = Column(Integer, ForeignKey("creators.id", ondelete="SET NULL"), nullable=True)
    external_video_id = Column(String(100), nullable=True, index=True)
    platform = Column(String(50), default="youtube")
    title = Column(String(500), nullable=False)
    url = Column(String(1000), nullable=False)
    duration_seconds = Column(Float, nullable=True)
    resolution = Column(String(50), nullable=True)
    downloaded_path = Column(String(1000), nullable=True)
    download_status = Column(String(50), default="pending")  # pending, downloading, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)

    creator = relationship("Creator", back_populates="source_videos")
    clip_projects = relationship("ClipProject", back_populates="source_video")


class RightsRecord(Base):
    __tablename__ = "rights_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    license_type = Column(String(100), nullable=False)  # commercial_clipping_grant, cc_by, direct_agreement
    rights_verified = Column(Boolean, default=False)
    verification_source = Column(String(255), nullable=False)
    evidence_text = Column(Text, nullable=False)
    evidence_url = Column(String(1000), nullable=True)
    verified_at = Column(DateTime, default=datetime.utcnow)
    verifier_notes = Column(Text, nullable=True)

    campaign = relationship("Campaign", back_populates="rights_records")


class ClipProject(Base):
    __tablename__ = "clip_projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    source_video_id = Column(Integer, ForeignKey("source_videos.id", ondelete="CASCADE"), nullable=False)
    external_project_id = Column(String(100), nullable=True, index=True)
    service_provider = Column(String(50), default="opusclip")
    status = Column(String(50), default="created", index=True)  # created, processing, completed, failed
    clips_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="clip_projects")
    source_video = relationship("SourceVideo", back_populates="clip_projects")
    clips = relationship("Clip", back_populates="project", cascade="all, delete-orphan")


class Clip(Base):
    __tablename__ = "clips"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("clip_projects.id", ondelete="CASCADE"), nullable=False)
    external_clip_id = Column(String(100), nullable=True, index=True)
    title = Column(String(500), nullable=True)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    download_url = Column(String(1000), nullable=True)
    local_raw_path = Column(String(1000), nullable=True)
    virality_score = Column(Float, default=0.0)
    status = Column(String(50), default="raw", index=True)  # raw, analyzed, ready_for_render, rendering, rendered, rejected
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("ClipProject", back_populates="clips")
    score = relationship("ClipScore", back_populates="clip", uselist=False, cascade="all, delete-orphan")
    commentary = relationship("Commentary", back_populates="clip", uselist=False, cascade="all, delete-orphan")
    animation = relationship("Animation", back_populates="clip", uselist=False, cascade="all, delete-orphan")
    voiceover = relationship("Voiceover", back_populates="clip", uselist=False, cascade="all, delete-orphan")
    final_video = relationship("FinalVideo", back_populates="clip", uselist=False, cascade="all, delete-orphan")


class ClipScore(Base):
    __tablename__ = "clip_scores"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clip_id = Column(Integer, ForeignKey("clips.id", ondelete="CASCADE"), unique=True, nullable=False)
    overall_score = Column(Float, nullable=False)
    hook_strength = Column(Float, nullable=False)
    story_continuity = Column(Float, nullable=False)
    audio_clarity = Column(Float, nullable=False)
    visual_clarity = Column(Float, nullable=False)
    emotional_engagement = Column(Float, nullable=False)
    originality_potential = Column(Float, nullable=False)
    evaluation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    clip = relationship("Clip", back_populates="score")


class Commentary(Base):
    __tablename__ = "commentary"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clip_id = Column(Integer, ForeignKey("clips.id", ondelete="CASCADE"), unique=True, nullable=False)
    hook = Column(Text, nullable=False)
    context_intro = Column(Text, nullable=False)
    body_commentary = Column(Text, nullable=False)
    closing_statement = Column(Text, nullable=False)
    full_script = Column(Text, nullable=False)
    word_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    clip = relationship("Clip", back_populates="commentary")


class Animation(Base):
    __tablename__ = "animations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clip_id = Column(Integer, ForeignKey("clips.id", ondelete="CASCADE"), unique=True, nullable=False)
    character_name = Column(String(100), default="Stickman")
    timeline_json = Column(Text, nullable=False)  # JSON list of {time, action, duration, position}
    overlay_video_path = Column(String(1000), nullable=True)
    status = Column(String(50), default="generated")
    created_at = Column(DateTime, default=datetime.utcnow)

    clip = relationship("Clip", back_populates="animation")


class Voiceover(Base):
    __tablename__ = "voiceovers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clip_id = Column(Integer, ForeignKey("clips.id", ondelete="CASCADE"), unique=True, nullable=False)
    voice_profile = Column(String(100), default="en-US-ChristopherNeural")
    speed_rate = Column(Float, default=1.0)
    audio_file_path = Column(String(1000), nullable=False)
    subtitles_srt_path = Column(String(1000), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    clip = relationship("Clip", back_populates="voiceover")


class FinalVideo(Base):
    __tablename__ = "final_videos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    clip_id = Column(Integer, ForeignKey("clips.id", ondelete="CASCADE"), unique=True, nullable=False)
    rendered_video_path = Column(String(1000), nullable=False)
    thumbnail_path = Column(String(1000), nullable=True)
    aspect_ratio = Column(String(20), default="9:16")
    resolution = Column(String(50), default="1080x1920")
    file_size_bytes = Column(Integer, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    monetization_status = Column(String(20), default="YELLOW", index=True)  # GREEN, YELLOW, RED
    guardian_checks_json = Column(Text, nullable=True)
    render_status = Column(String(50), default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)

    clip = relationship("Clip", back_populates="final_video")
    uploads = relationship("Upload", back_populates="final_video", cascade="all, delete-orphan")


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    channel_id = Column(Integer, ForeignKey("channels.id", ondelete="CASCADE"), nullable=False)
    final_video_id = Column(Integer, ForeignKey("final_videos.id", ondelete="CASCADE"), nullable=False)
    youtube_video_id = Column(String(100), unique=True, nullable=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    tags_json = Column(Text, nullable=True)
    privacy_status = Column(String(50), default="public")
    published_at = Column(DateTime, nullable=True)
    scheduled_at = Column(DateTime, nullable=True)
    upload_status = Column(String(50), default="queued", index=True)  # queued, uploading, published, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    channel = relationship("Channel", back_populates="uploads")
    final_video = relationship("FinalVideo", back_populates="uploads")
    analytics = relationship("Analytics", back_populates="upload", cascade="all, delete-orphan")
    earnings = relationship("Earnings", back_populates="upload")


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    upload_id = Column(Integer, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    watch_time_minutes = Column(Float, default=0.0)
    average_view_duration_seconds = Column(Float, default=0.0)
    subscribers_gained = Column(Integer, default=0)
    estimated_youtube_revenue = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow, index=True)

    upload = relationship("Upload", back_populates="analytics")


class Earnings(Base):
    __tablename__ = "earnings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    upload_id = Column(Integer, ForeignKey("uploads.id", ondelete="SET NULL"), nullable=True)
    total_views = Column(Integer, default=0)
    qualified_views = Column(Integer, default=0)
    reward_rate = Column(Float, default=0.0)
    pending_amount = Column(Float, default=0.0)
    approved_amount = Column(Float, default=0.0)
    paid_amount = Column(Float, default=0.0)
    currency = Column(String(10), default="USD")
    status = Column(String(50), default="pending", index=True)  # pending, approved, paid, rejected
    payout_notes = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    campaign = relationship("Campaign", back_populates="earnings")
    upload = relationship("Upload", back_populates="earnings")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    task_type = Column(String(100), nullable=False, index=True)
    target_entity_type = Column(String(50), nullable=True)
    target_entity_id = Column(Integer, nullable=True)
    status = Column(String(50), default="PENDING", index=True)  # PENDING, RUNNING, COMPLETED, FAILED, RETRYING, BLOCKED, CANCELLED
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    logs = relationship("TaskLog", back_populates="task", cascade="all, delete-orphan")


class TaskLog(Base):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    log_level = Column(String(20), default="INFO")
    message = Column(Text, nullable=False)
    metadata_json = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    task = relationship("Task", back_populates="logs")


class ApiIntegration(Base):
    __tablename__ = "api_integrations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    provider = Column(String(100), unique=True, nullable=False, index=True)
    is_configured = Column(Boolean, default=False)
    auth_status = Column(String(50), default="unconfigured")  # unconfigured, valid, invalid, expired
    last_tested_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    config_metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="general")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
