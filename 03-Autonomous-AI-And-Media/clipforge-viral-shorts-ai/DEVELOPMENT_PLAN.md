# CLIPFORGE AI - DEVELOPMENT PLAN

**Autonomous AI Clipping, Creator Campaign & YouTube Publishing Platform**
*Target Environment: Windows 11, Python 3.10+, FFmpeg 7.1, NVIDIA RTX 2050 (optional acceleration, cloud inference priority)*

---

## 1. Executive Summary & Strategy
ClipForge AI is an enterprise-grade autonomous pipeline designed to discover commercial creator clipping campaigns, evaluate rights and profitability, process long-form content into high-virality short clips via OpusClip, enrich clips with Gemini-powered context-aware commentary, overlay a custom 10-state animated Stickman mascot, generate synchronized Edge-TTS voiceovers and subtitles, enforce strict Monetization Guardian compliance (GREEN/YELLOW/RED), publish to YouTube via OAuth 2.0 / Data API v3, and track separate campaign and ad earnings.

Development follows a strict 7-phase architecture with validation gates at every phase.

---

## 2. Phase-by-Phase Roadmap

### Phase 1: Project Foundation & Core Infrastructure
- **Objective:** Establish the modular foundation, database models, logging infrastructure, configuration manager, and base FastAPI application.
- **Components:**
  - `core/config.py`: Environment-driven settings using Pydantic Settings.
  - `core/database.py`: SQLAlchemy engine, session lifecycle, connection pooling.
  - `core/models.py`: 21 distinct tables (users, channels, campaigns, campaign_rules, creators, source_videos, rights_records, clip_projects, clips, clip_scores, commentary, animations, voiceovers, final_videos, uploads, analytics, earnings, tasks, task_logs, api_integrations, settings).
  - `core/logger.py`: Rotating file logger with structured output and error stack captures.
  - `web/app.py`: FastAPI server with static files, CORS, and API routing.
  - `tests/test_database.py`: Validation tests for table creation, relational integrity, and indexing.

### Phase 2: Campaign Discovery & Gemini Intelligence
- **Objective:** Implement campaign connectors, browser automation hooks, and the Gemini AI multi-criteria selection engine.
- **Components:**
  - `integrations/campaign_connectors/`: Abstract base connector, marketplace adapter, and Playwright browser adapter.
  - `engines/discovery.py`: Discovery engine that coordinates connector scans, parses requirements, and stores raw campaign data.
  - `engines/gemini_engine.py`: Structured Gemini 1.5/2.0 API client with task-specific prompt templates, token tracking, retry mechanisms, and JSON schemas.
  - `engines/campaign_evaluator.py`: AI multi-factor scoring (payment 30%, content 20%, deadline 15%, rights 15%, audience 10%, reliability 10%) and mandatory gate verification.
  - `tests/test_campaign_evaluator.py`: Unit tests for scoring logic, rejection criteria, and JSON output parsing.

### Phase 3: OpusClip Integration & Clip Retrieval
- **Objective:** Integrate with OpusClip via official REST API connector and handle clip lifecycle management.
- **Components:**
  - `integrations/opusclip_client.py`: Complete implementation of project creation, video submission, polling, clip retrieval, metadata parsing, and download streaming.
  - `engines/clip_evaluator.py`: Post-generation clip analysis (virality hooks, audio clarity, emotional engagement, deduplication).
  - Graceful degradation: Clearly flags missing API credentials in UI/database without mock false positives.
  - `tests/test_opusclip_client.py`: Mocked HTTP test suite validating request payloads, polling states, and error handling.

### Phase 4: Creative Transformation (Commentary, Stickman, Voice, Subtitles & FFmpeg)
- **Objective:** Transform raw clips into high-retention, original transformed media with original commentary, voiceover, animated Stickman, and 9:16 vertical rendering.
- **Components:**
  - `assets/stickman/`: 10 distinct original animated SVG vectors (Idle, Talking, Pointing, Surprised, Laughing, Thinking, Explaining, Warning, Celebrating, Waving).
  - `engines/stickman_engine.py`: Animation compositor converting Gemini timeline instructions into overlay sequences.
  - `engines/commentary_engine.py`: Video-context-aware hook, narrative progression, and closing attribution generation.
  - `engines/voice_engine.py`: Microsoft Edge-TTS integration, subtitle word timing generation (VTT/SRT), and audio loudness normalization (-14 LUFS).
  - `engines/video_renderer.py`: FFmpeg pipeline handling smart reframing, aspect ratio conversion (1080x1920 vertical / 1920x1080 horizontal), watermark/mascot compositing, audio ducking, and preview frame extraction.
  - `tests/test_video_renderer.py`, `tests/test_stickman_engine.py`: Rendering integration tests.

### Phase 5: Monetization Guardian & YouTube Publishing
- **Objective:** Ensure copyright and commercial compliance through a strict 3-tier status system (GREEN, YELLOW, RED) and execute secure YouTube publishing.
- **Components:**
  - `engines/rights_guardian.py`: Monetization Guardian implementing the 10-point compliance check and license evidence storage. Only GREEN videos may proceed to publish.
  - `integrations/youtube_client.py` & `engines/youtube_publisher.py`: Google OAuth 2.0 authentication, token refresh, resumable upload chunking, metadata generation (SEO title, description, tags, hashtags), schedule publication, and duplicate prevention.
  - `tests/test_rights_guardian.py`, `tests/test_youtube_publisher.py`.

### Phase 6: Analytics, Earnings Tracking & Background Scheduler
- **Objective:** Real-time analytics tracking, campaign payout tracking vs ad revenue, and resilient background task automation.
- **Components:**
  - `engines/analytics_engine.py`: YouTube Analytics sync and Campaign Earnings calculation (qualified vs pending views, payout rates).
  - `core/scheduler.py`: APScheduler persistent job store, periodic campaign scans, analytics synchronization, and health checks.
  - `core/orchestrator.py`: Master task state machine (START -> DISCOVERY -> EVALUATION -> OPUSCLIP -> COMMENTARY -> STICKMAN -> VOICE -> RENDER -> GUARDIAN -> PUBLISH -> ANALYTICS -> COMPLETE) with crash recovery.

### Phase 7: Comprehensive UI Dashboard, Packaging & End-to-End Verification
- **Objective:** Deliver a dark-mode SaaS dashboard with 14 interactive views, live status indicators, Chart.js analytics, error logs, and one-click `start.bat` launcher.
- **Components:**
  - Complete frontend in `web/static/` (HTML5, CSS3, Vanilla JS, Chart.js, SVG icons).
  - End-to-end integration tests verifying the full flow.
  - Windows `start.bat` setup and launcher script.
  - Complete documentation and `.env.example`.
