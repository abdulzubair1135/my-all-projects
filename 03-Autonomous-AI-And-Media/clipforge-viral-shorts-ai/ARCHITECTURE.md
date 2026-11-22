# CLIPFORGE AI - SYSTEM ARCHITECTURE

## 1. High-Level Architecture Diagram

```
+----------------------------------------------------------------------------------------------------+
|                                      FRONTEND USER INTERFACE                                       |
|  HTML5 / CSS3 (Dark Theme) / Vanilla JS / Chart.js / EventSource Real-time Updates / 14 Dashboard Tabs  |
+--------------------------------------------------+-------------------------------------------------+
                                                   | HTTP / REST API
                                                   v
+----------------------------------------------------------------------------------------------------+
|                                    FASTAPI BACKEND SERVICE                                         |
|  CORS Middleware | Static Files Mount | Pydantic Request/Response Validation | Dependency Injection  |
|  Route Handlers: /api/campaigns, /api/clips, /api/render, /api/publishing, /api/tasks, /api/settings |
+------------------------+---------------------------------------------------+-----------------------+
                         |                                                   |
                         v                                                   v
+----------------------------------------------------+   +-------------------------------------------+
|               CORE ORCHESTRATOR                    |   |           DATABASE LAYER (SQLite)         |
|  - Finite State Machine Pipeline                   |   |  - SQLAlchemy 2.0 ORM Engine              |
|  - Crash Recovery & Resumption                     |<->|  - 21 Normalized Relational Tables        |
|  - Task Execution & Retry Logic                    |   |  - Indexed Queries & Constraints          |
|  - Audit Log Tracking                              |   |  - Alembic Migration Ready                |
+------------------------+---------------------------+   +-------------------------------------------+
                         |
       +-----------------+---------------------------------+
       |                 |                                 |
       v                 v                                 v
+--------------+  +--------------+                  +--------------+
| DISCOVERY    |  | EVALUATION   |                  | OPUSCLIP     |
| ENGINE       |  | & GEMINI     |                  | CONNECTOR    |
| - Connectors |  | - Analysis   |                  | - API Client |
| - Playwright |  | - Scoring    |                  | - Projects   |
| - Parser     |  | - Prompts    |                  | - Downloads  |
+--------------+  +--------------+                  +--------------+
       |                 |                                 |
       +-----------------+---------------------------------+
                         |
       +-----------------+---------------------------------+
       |                 |                                 |
       v                 v                                 v
+--------------+  +--------------+                  +--------------+
| STICKMAN     |  | VOICE &      |                  | VIDEO        |
| MASCOT       |  | SUBTITLES    |                  | RENDERER     |
| - 10 States  |  | - Edge-TTS   |                  | - FFmpeg 7.1 |
| - Vector SVG |  | - SRT/VTT    |                  | - 9:16 Vert. |
| - Compositor |  | - Loudness   |                  | - Smart Crop |
+--------------+  +--------------+                  +--------------+
                         |
       +-----------------+---------------------------------+
       |                 |                                 |
       v                 v                                 v
+--------------+  +--------------+                  +--------------+
| MONETIZATION |  | YOUTUBE      |                  | ANALYTICS &  |
| GUARDIAN     |  | PUBLISHER    |                  | EARNINGS     |
| - GREEN/YEL/ |  | - OAuth 2.0  |                  | - View Sync  |
|   RED Checks |  | - Data API   |                  | - YouTube Ad |
| - Rights Log |  | - Resumable  |                  | - Campaign $ |
+--------------+  +--------------+                  +--------------+
                         ^
                         |
+----------------------------------------------------+
|               APSCHEDULER SERVICE                  |
|  - Background Job Execution & Cron Timers          |
|  - Automated Ingestion & Daily Analytics Sync      |
+----------------------------------------------------+
```

## 2. Component Descriptions

### A. Core Orchestrator (`core/orchestrator.py`)
- Acts as the central pipeline coordinator.
- Enforces state transitions: `PENDING` -> `RUNNING` -> `COMPLETED` / `FAILED` / `RETRYING` / `BLOCKED`.
- Persists execution state in the `tasks` and `task_logs` tables so processing recovers transparently upon system restart.

### B. Campaign Discovery Engine (`engines/discovery.py`)
- Multi-source connector architecture.
- Modular adapters for creator marketplaces and web scraping via Playwright.
- Extracts financial rewards, view tiers, terms of service, commercial clipping rights, and allowed video URLs.

### C. Gemini AI Intelligence Engine (`engines/gemini_engine.py`)
- Interfaces with Google Gemini API via official structured outputs.
- Tasks:
  1. Campaign evaluation and viability scoring.
  2. Clip transcript and visual analysis.
  3. Original hook, narrative, and attribution writing.
  4. Stickman animation timeline generation.
  5. YouTube SEO optimization (titles, descriptions, tags, hashtag recommendations).
- Strictly isolated: Gemini generates validated JSON parameters; Python executes OS and rendering operations.

### D. Rights Verification & Monetization Guardian (`engines/rights_guardian.py`)
- Safeguards YouTube compliance and legal commercial usage.
- Evaluates 10 safety checkpoints:
  1. Verified commercial clipping permissions.
  2. Campaign authorization for YouTube distribution.
  3. Original commentary depth.
  4. Creative transformation score.
  5. Non-duplication / non-repetitive content validation.
  6. Audio copyright safety assessment.
  7. Metadata honesty (anti-clickbait).
  8. Community Guidelines compliance.
  9. Advertiser suitability.
  10. License evidence persistence.
- Classification:
  - **GREEN**: Fully eligible for automatic publication queue.
  - **YELLOW**: Held for user inspection / missing metadata.
  - **RED**: Strict reject (no publishing allowed).

### E. OpusClip Integration (`integrations/opusclip_client.py`)
- Interacts with OpusClip's official API for automated video ingest, speech detection, highlight detection, and 9:16 vertical clip splitting.
- Handles webhook / polling state verification and direct file streaming.
- Implements an adapter pattern: when API keys are absent, surfaces configured status to the dashboard without falsifying results.

### F. Stickman Character & Animation Engine (`engines/stickman_engine.py`)
- Original vector mascot designed with 10 expressive emotional states:
  1. `idle`: Baseline stance, blinking, breathing.
  2. `talking`: Lip-sync mouth animation.
  3. `pointing`: Directing user attention to viral moments.
  4. `surprised`: Wide eyes, exclamation shock.
  5. `laughing`: Joyful bouncing animation.
  6. `thinking`: Pensive stance with thought bubble.
  7. `explaining`: Hand gesture pedagogical pose.
  8. `warning`: Caution flag / hand alert.
  9. `celebrating`: Confetti / victory arms.
  10. `waving`: Friendly welcome/outro gesture.
- Generates transparent PNG sequences / animated SVG overlays composited via FFmpeg overlay filters with millisecond precision.

### G. Voice & Subtitle Engine (`engines/voice_engine.py`)
- Generates studio-grade vocal tracks using Microsoft Edge-TTS (`edge-tts`).
- Configurable voice actors (e.g. `en-US-ChristopherNeural`, `en-US-JennyNeural`).
- Outputs timed subtitles (.srt / .vtt) synchronized with the voice track.
- Performs audio normalization to standard EBU R128 / -14 LUFS loudness.

### H. Video Rendering Engine (`engines/video_renderer.py`)
- Executes FFmpeg hardware-accelerated / CPU-optimized video pipeline.
- Compositing layers:
  1. Base clip (cropped to 1080x1920 vertical or 1920x1080 horizontal).
  2. Animated Stickman overlay positioned dynamically according to Gemini cues.
  3. Styled subtitle burned-in overlay.
  4. Audio mixer (original background audio ducked during voiceover commentary).
  5. High-resolution thumbnail capture at peak hook timestamp.

### I. YouTube Automation Engine (`engines/youtube_publisher.py` & `integrations/youtube_client.py`)
- Google OAuth 2.0 flow with refresh token management.
- Resumable video uploads via YouTube Data API v3.
- Rate limit and daily upload quota tracking.
- Pre-upload duplicate hash verification to prevent duplicate strikes.

### J. Analytics & Earnings Tracker (`engines/analytics_engine.py`)
- Separates two distinct revenue streams:
  1. **Campaign Revenue**: View-based rewards per 1K, 100K, 1M qualified views based on verified campaign rules.
  2. **YouTube Ad Revenue**: Estimated partner earnings collected via YouTube Analytics API.
- Stores historical performance logs in SQLite and provides aggregated datasets for Chart.js visualization.
