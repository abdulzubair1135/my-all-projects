# ClipForge AI
### Autonomous AI Clipping, Creator Campaign & YouTube Publishing Platform

**ClipForge AI** is a production-grade software platform that automates creator clipping business operations: discovering clipping bounties, evaluating commercial usage rights, generating vertical clips, enriching footage with Gemini commentary and custom animated Stickman choreography, enforcing a 10-point Monetization Guardian compliance check, publishing to YouTube via Google OAuth 2.0 / Data API v3, and tracking views, campaign bounties, and ad revenue.

---

## Key Features

1. **Campaign Discovery Engine**: Modular connector architecture featuring marketplace ingestion and persistent Playwright browser automation.
2. **AI Campaign Evaluator**: Gemini-powered multi-factor ranking (Payment 30%, Content 20%, Deadline 15%, Rights 15%, Audience 10%, Reliability 10%) with strict mandatory gate enforcement.
3. **OpusClip REST Integration**: Official client adapter (`integrations/opusclip_client.py`) for automated long-form video repurposing and highlight extraction.
4. **Original Commentary Engine**: Contextual story hooks, body narrative, and closing statements with explicit source creator attribution.
5. **Stickman Character Mascot Engine**: 10 expressive emotional vector states (`idle`, `talking`, `pointing`, `surprised`, `laughing`, `thinking`, `explaining`, `warning`, `celebrating`, `waving`) dynamically composited over videos using FFmpeg.
6. **Neural Voice & Timed Subtitles**: Microsoft Edge-TTS speech generation with word/sentence boundary synchronization and -14 LUFS loudness normalization.
7. **Production FFmpeg Rendering**: 1080×1920 vertical (9:16) reframing, commentary audio ducking (background audio lowered to 25%), styled subtitle burn-in, and thumbnail extraction.
8. **Monetization Guardian**: 10-point legal, copyright, and originality check. Categorizes candidate videos into **GREEN** (eligible for automated queue), **YELLOW** (operator inspection required), and **RED** (strictly rejected).
9. **YouTube Automation**: Resumable chunked video uploads, metadata SEO generation, daily upload quota safety, and duplicate hash prevention.
10. **Dual Revenue Accounting**: Separate tracking of view-based campaign bounties ($/1K views) from YouTube AdSense partner earnings.
11. **Persistent Task Orchestrator & Recovery**: 17-stage task pipeline with automatic state resumption after process termination or Windows restarts.
12. **Modern Dark-Mode Dashboard**: Responsive SaaS UI with 14 functional views, Chart.js analytics, and real-time log inspector.

---

## Quick Start (Windows 11)

### 1. Launch with One Click
Double-click `start.bat` in the project root:
```cmd
start.bat
```
The startup script automatically:
- Checks Python 3.10+
- Checks and verifies FFmpeg
- Installs dependencies from `requirements.txt`
- Seeds default SQLite database tables
- Starts the FastAPI server at `http://127.0.0.1:8000`
- Opens the dashboard in your default browser.

### 2. Manual Launch
```cmd
python -m pip install -r requirements.txt
python -m core.init_data
python -m uvicorn web.app:app --host 127.0.0.1 --port 8000
```
Open your browser at `http://localhost:8000`.

---

## Configuration (`.env`)

Copy `.env.example` to `.env` and configure your credentials:
```env
# Application
APP_NAME=ClipForge AI
HOST=127.0.0.1
PORT=8000
SECRET_KEY=your-secure-random-key

# Database
DATABASE_URL=sqlite:///./data/clipforge.db

# Google Gemini AI (Optional for AI analysis, fallback heuristics built-in)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# OpusClip API (Optional, adapter surfaces configuration status)
OPUSCLIP_API_KEY=your_opusclip_api_key_here
OPUSCLIP_API_BASE_URL=https://api.opus.pro/v1

# YouTube Publishing & OAuth
YOUTUBE_CLIENT_SECRETS_FILE=./client_secrets.json
YOUTUBE_TOKEN_FILE=./data/youtube_token.json
DAILY_PUBLISH_LIMIT=5

# Voice & Subtitles
VOICE_DEFAULT_PROFILE=en-US-ChristopherNeural
VOICE_DEFAULT_SPEED=1.0

# Video Rendering
DEFAULT_VIDEO_WIDTH=1080
DEFAULT_VIDEO_HEIGHT=1920
DEFAULT_ASPECT_RATIO=9:16
```

---

## Running Automated Tests

Run the full pytest suite (31 comprehensive unit and integration tests):
```cmd
python -m pytest -v
```

Test coverage includes:
- SQLite relational integrity and cascading deletes
- Mandatory campaign rejection without commercial rights
- OpusClip unconfigured status handling and clip deduplication
- Stickman vector asset generation and FFmpeg filter compilation
- Real FFmpeg vertical 9:16 rendering and audio ducking
- Monetization Guardian 10-point compliance checking (GREEN, YELLOW, RED)
- YouTube daily upload quota enforcement and duplicate prevention
- Orchestrator crash recovery and full pipeline execution
- FastAPI REST endpoints.

---

## Directory Scaffolding

```
new video maker ! viral/
├── core/
│   ├── config.py             # App settings and directory init
│   ├── database.py           # SQLite engine, sessions, foreign keys
│   ├── models.py             # 21 SQLAlchemy relational models
│   ├── orchestrator.py       # Central 17-stage task pipeline
│   ├── scheduler.py          # APScheduler background cron jobs
│   ├── logger.py             # Rotating file logger
│   ├── security.py           # Password hashing & secret encryption
│   └── init_data.py          # Database seeding script
├── engines/
│   ├── discovery.py          # Multi-source campaign scanner
│   ├── campaign_evaluator.py # Gemini multi-factor campaign ranking
│   ├── rights_guardian.py    # Monetization Guardian 10-point check
│   ├── gemini_engine.py      # Structured JSON Gemini intelligence
│   ├── commentary_engine.py  # Original scriptwriter
│   ├── stickman_engine.py    # Stickman animation compositor
│   ├── stickman_assets.py    # 10 original vector SVG mascots
│   ├── voice_engine.py       # Edge-TTS voice synthesis & SRT generator
│   ├── video_renderer.py     # FFmpeg 9:16 vertical video renderer
│   ├── youtube_publisher.py  # Publishing queue & quota manager
│   └── analytics_engine.py   # Dual-stream earnings tracker
├── integrations/
│   ├── opusclip_client.py    # OpusClip REST API client
│   ├── youtube_client.py     # Google OAuth 2.0 & Data API v3 client
│   └── campaign_connectors/  # Base & Playwright marketplace connectors
├── web/
│   ├── app.py                # FastAPI server & route registration
│   ├── routes/               # 9 REST endpoint modules
│   └── static/
│       ├── css/style.css     # Dark-mode dashboard stylesheet
│       ├── js/api.js         # Unified API client
│       ├── js/app.js         # Single-page dashboard controller
│       └── index.html        # 14-page responsive dashboard UI
├── assets/stickman/          # Vector SVG & transparent PNG assets
├── data/                     # Database, logs, downloads, outputs
├── tests/                    # 31 automated test cases
├── start.bat                 # Windows 11 single launcher
├── ARCHITECTURE.md           # System architecture documentation
├── DATABASE_SCHEMA.md        # Database schema specifications
├── DEVELOPMENT_PLAN.md       # Roadmap & engineering plan
├── INTEGRATION_STATUS.md     # External API status tracker
└── DEVELOPMENT_STATUS.md     # Completed feature checklist
```

---

## Monetization Guardian Governance

The Monetization Guardian enforces 10 strict checkpoints:
1. **Commercial Rights**: Verified explicit grant from campaign/creator.
2. **Platform Permissions**: YouTube authorized as a publishing medium.
3. **Commentary Depth**: Minimum 10 words of context-aware narration.
4. **Multi-layer Transformation**: Animated mascot + commentary + subtitles.
5. **Retention Standard**: Shorts duration conforming to 10s–60s curve.
6. **Duplicate Prevention**: MD5 content hashing against publication history.
7. **Audio Copyright Safety**: Background audio ducked to 25% under commentary.
8. **Metadata Honesty**: Strict exclusion of deceptive clickbait keywords.
9. **Community Guidelines**: Safety keyword validation.
10. **Advertiser Suitability**: Brand-safe content screening.

**Statuses:**
- **GREEN**: Fully eligible for automated publishing.
- **YELLOW**: Held for operator review.
- **RED**: Strictly blocked from publication.

*Notice: GREEN status certifies internal compliance with platform terms, but does not constitute an external guarantee of YouTube monetization.*
