# CLIPFORGE AI - DATABASE SCHEMA SPECIFICATION

The ClipForge AI database uses SQLite with SQLAlchemy 2.0 ORM, strict foreign key constraints, indexes on frequent query paths, and timestamps on all records.

---

## Entity Relationship Overview

```
users (1) ---> (M) channels (1) ---> (M) uploads
campaigns (1) ---> (M) campaign_rules
campaigns (1) ---> (M) rights_records
campaigns (1) ---> (M) clip_projects
creators (1) ---> (M) campaigns
creators (1) ---> (M) source_videos
source_videos (1) ---> (M) clip_projects
clip_projects (1) ---> (M) clips
clips (1) ---> (1) clip_scores
clips (1) ---> (1) commentary
clips (1) ---> (1) animations
clips (1) ---> (1) voiceovers
clips (1) ---> (1) final_videos (1) ---> (M) uploads
uploads (1) ---> (M) analytics
campaigns (1) ---> (M) earnings
tasks (1) ---> (M) task_logs
```

---

## Table Definitions

### 1. `users`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `username`: VARCHAR(100) NOT NULL UNIQUE
- `email`: VARCHAR(255) NOT NULL UNIQUE
- `hashed_password`: VARCHAR(255) NOT NULL
- `role`: VARCHAR(50) DEFAULT 'admin'
- `is_active`: BOOLEAN DEFAULT 1
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 2. `channels`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `user_id`: INTEGER REFERENCES users(id) ON DELETE CASCADE
- `youtube_channel_id`: VARCHAR(100) UNIQUE
- `channel_title`: VARCHAR(255) NOT NULL
- `channel_description`: TEXT
- `thumbnail_url`: VARCHAR(500)
- `subscriber_count`: INTEGER DEFAULT 0
- `video_count`: INTEGER DEFAULT 0
- `oauth_credentials_json`: TEXT -- Encrypted token storage
- `is_active`: BOOLEAN DEFAULT 1
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 3. `creators`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `name`: VARCHAR(255) NOT NULL
- `platform`: VARCHAR(50) DEFAULT 'youtube'
- `profile_url`: VARCHAR(500)
- `handle`: VARCHAR(100)
- `avatar_url`: VARCHAR(500)
- `verified`: BOOLEAN DEFAULT 0
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 4. `campaigns`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `creator_id`: INTEGER REFERENCES creators(id) ON DELETE SET NULL
- `external_campaign_id`: VARCHAR(100) UNIQUE
- `source_platform`: VARCHAR(100) NOT NULL
- `campaign_name`: VARCHAR(255) NOT NULL
- `campaign_url`: VARCHAR(500)
- `status`: VARCHAR(50) DEFAULT 'active' -- active, paused, expired, completed
- `deadline`: DATETIME
- `reward_per_1k_views`: FLOAT DEFAULT 0.0
- `reward_per_100k_views`: FLOAT DEFAULT 0.0
- `reward_per_1m_views`: FLOAT DEFAULT 0.0
- `max_reward`: FLOAT
- `currency`: VARCHAR(10) DEFAULT 'USD'
- `commercial_rights_granted`: BOOLEAN DEFAULT 0
- `youtube_allowed`: BOOLEAN DEFAULT 1
- `minimum_requirements`: TEXT
- `payment_conditions`: TEXT
- `content_restrictions`: TEXT
- `raw_data_json`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 5. `campaign_rules`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `campaign_id`: INTEGER REFERENCES campaigns(id) ON DELETE CASCADE
- `rule_type`: VARCHAR(100) NOT NULL -- duration, watermark, attribution, hashtag, sound
- `rule_description`: TEXT NOT NULL
- `is_mandatory`: BOOLEAN DEFAULT 1
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 6. `source_videos`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `creator_id`: INTEGER REFERENCES creators(id) ON DELETE SET NULL
- `external_video_id`: VARCHAR(100)
- `platform`: VARCHAR(50) DEFAULT 'youtube'
- `title`: VARCHAR(500) NOT NULL
- `url`: VARCHAR(1000) NOT NULL
- `duration_seconds`: FLOAT
- `resolution`: VARCHAR(50)
- `downloaded_path`: VARCHAR(1000)
- `download_status`: VARCHAR(50) DEFAULT 'pending' -- pending, downloading, completed, failed
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 7. `rights_records`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `campaign_id`: INTEGER REFERENCES campaigns(id) ON DELETE CASCADE
- `license_type`: VARCHAR(100) NOT NULL -- commercial_clipping_grant, creative_commons, creator_agreement
- `rights_verified`: BOOLEAN DEFAULT 0
- `verification_source`: VARCHAR(255) NOT NULL
- `evidence_text`: TEXT NOT NULL
- `evidence_url`: VARCHAR(1000)
- `verified_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `verifier_notes`: TEXT

### 8. `clip_projects`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `campaign_id`: INTEGER REFERENCES campaigns(id) ON DELETE CASCADE
- `source_video_id`: INTEGER REFERENCES source_videos(id) ON DELETE CASCADE
- `external_project_id`: VARCHAR(100) -- OpusClip project ID
- `service_provider`: VARCHAR(50) DEFAULT 'opusclip'
- `status`: VARCHAR(50) DEFAULT 'created' -- created, processing, completed, failed
- `clips_count`: INTEGER DEFAULT 0
- `error_message`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 9. `clips`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `project_id`: INTEGER REFERENCES clip_projects(id) ON DELETE CASCADE
- `external_clip_id`: VARCHAR(100)
- `title`: VARCHAR(500)
- `start_time`: FLOAT NOT NULL
- `end_time`: FLOAT NOT NULL
- `duration`: FLOAT NOT NULL
- `download_url`: VARCHAR(1000)
- `local_raw_path`: VARCHAR(1000)
- `virality_score`: FLOAT DEFAULT 0.0
- `status`: VARCHAR(50) DEFAULT 'raw' -- raw, analyzed, ready_for_render, rendering, rendered, rejected
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 10. `clip_scores`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `clip_id`: INTEGER REFERENCES clips(id) ON DELETE CASCADE UNIQUE
- `overall_score`: FLOAT NOT NULL
- `hook_strength`: FLOAT NOT NULL
- `story_continuity`: FLOAT NOT NULL
- `audio_clarity`: FLOAT NOT NULL
- `visual_clarity`: FLOAT NOT NULL
- `emotional_engagement`: FLOAT NOT NULL
- `originality_potential`: FLOAT NOT NULL
- `evaluation_reason`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 11. `commentary`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `clip_id`: INTEGER REFERENCES clips(id) ON DELETE CASCADE UNIQUE
- `hook`: TEXT NOT NULL
- `context_intro`: TEXT NOT NULL
- `body_commentary`: TEXT NOT NULL
- `closing_statement`: TEXT NOT NULL
- `full_script`: TEXT NOT NULL
- `word_count`: INTEGER DEFAULT 0
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 12. `animations`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `clip_id`: INTEGER REFERENCES clips(id) ON DELETE CASCADE UNIQUE
- `character_name`: VARCHAR(100) DEFAULT 'Stickman'
- `timeline_json`: TEXT NOT NULL -- List of {time, action, duration, position}
- `overlay_video_path`: VARCHAR(1000)
- `status`: VARCHAR(50) DEFAULT 'generated'
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 13. `voiceovers`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `clip_id`: INTEGER REFERENCES clips(id) ON DELETE CASCADE UNIQUE
- `voice_profile`: VARCHAR(100) DEFAULT 'en-US-ChristopherNeural'
- `speed_rate`: FLOAT DEFAULT 1.0
- `audio_file_path`: VARCHAR(1000) NOT NULL
- `subtitles_srt_path`: VARCHAR(1000)
- `duration_seconds`: FLOAT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 14. `final_videos`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `clip_id`: INTEGER REFERENCES clips(id) ON DELETE CASCADE UNIQUE
- `rendered_video_path`: VARCHAR(1000) NOT NULL
- `thumbnail_path`: VARCHAR(1000)
- `aspect_ratio`: VARCHAR(20) DEFAULT '9:16'
- `resolution`: VARCHAR(50) DEFAULT '1080x1920'
- `file_size_bytes`: INTEGER
- `duration_seconds`: FLOAT
- `monetization_status`: VARCHAR(20) DEFAULT 'YELLOW' -- GREEN, YELLOW, RED
- `guardian_checks_json`: TEXT
- `render_status`: VARCHAR(50) DEFAULT 'completed'
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 15. `uploads`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `channel_id`: INTEGER REFERENCES channels(id) ON DELETE CASCADE
- `final_video_id`: INTEGER REFERENCES final_videos(id) ON DELETE CASCADE
- `youtube_video_id`: VARCHAR(100) UNIQUE
- `title`: VARCHAR(255) NOT NULL
- `description`: TEXT
- `tags_json`: TEXT
- `privacy_status`: VARCHAR(50) DEFAULT 'public' -- public, unlisted, private
- `published_at`: DATETIME
- `scheduled_at`: DATETIME
- `upload_status`: VARCHAR(50) DEFAULT 'queued' -- queued, uploading, published, failed
- `error_message`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 16. `analytics`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `upload_id`: INTEGER REFERENCES uploads(id) ON DELETE CASCADE
- `views`: INTEGER DEFAULT 0
- `likes`: INTEGER DEFAULT 0
- `comments`: INTEGER DEFAULT 0
- `watch_time_minutes`: FLOAT DEFAULT 0.0
- `average_view_duration_seconds`: FLOAT DEFAULT 0.0
- `subscribers_gained`: INTEGER DEFAULT 0
- `estimated_youtube_revenue`: FLOAT DEFAULT 0.0
- `recorded_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 17. `earnings`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `campaign_id`: INTEGER REFERENCES campaigns(id) ON DELETE CASCADE
- `upload_id`: INTEGER REFERENCES uploads(id) ON DELETE SET NULL
- `total_views`: INTEGER DEFAULT 0
- `qualified_views`: INTEGER DEFAULT 0
- `reward_rate`: FLOAT DEFAULT 0.0
- `pending_amount`: FLOAT DEFAULT 0.0
- `approved_amount`: FLOAT DEFAULT 0.0
- `paid_amount`: FLOAT DEFAULT 0.0
- `currency`: VARCHAR(10) DEFAULT 'USD'
- `status`: VARCHAR(50) DEFAULT 'pending' -- pending, approved, paid, rejected
- `payout_notes`: TEXT
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 18. `tasks`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `task_type`: VARCHAR(100) NOT NULL -- scan, evaluate, clip, commentary, render, publish, analytics
- `target_entity_type`: VARCHAR(50)
- `target_entity_id`: INTEGER
- `status`: VARCHAR(50) DEFAULT 'PENDING' -- PENDING, RUNNING, COMPLETED, FAILED, RETRYING, BLOCKED, CANCELLED
- `retry_count`: INTEGER DEFAULT 0
- `max_retries`: INTEGER DEFAULT 3
- `started_at`: DATETIME
- `completed_at`: DATETIME
- `error_details`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 19. `task_logs`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `task_id`: INTEGER REFERENCES tasks(id) ON DELETE CASCADE
- `log_level`: VARCHAR(20) DEFAULT 'INFO' -- DEBUG, INFO, WARNING, ERROR
- `message`: TEXT NOT NULL
- `metadata_json`: TEXT
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 20. `api_integrations`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `provider`: VARCHAR(100) NOT NULL UNIQUE -- gemini, opusclip, youtube, campaign_marketplace
- `is_configured`: BOOLEAN DEFAULT 0
- `auth_status`: VARCHAR(50) DEFAULT 'unconfigured' -- unconfigured, valid, invalid, expired
- `last_tested_at`: DATETIME
- `error_message`: TEXT
- `config_metadata_json`: TEXT
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### 21. `settings`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `key`: VARCHAR(100) NOT NULL UNIQUE
- `value`: TEXT NOT NULL
- `description`: TEXT
- `category`: VARCHAR(50) DEFAULT 'general'
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
