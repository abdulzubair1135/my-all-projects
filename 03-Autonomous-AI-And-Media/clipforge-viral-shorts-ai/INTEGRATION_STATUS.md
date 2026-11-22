# CLIPFORGE AI - INTEGRATION STATUS REPORT

This document maintains the real operational status of all third-party integrations and local subsystem adapters.

---

## 1. External Services Matrix

| Service | Category | Required Credentials | Status | Operational Capability / Fallback Mode |
| :--- | :--- | :--- | :--- | :--- |
| **Google Gemini API** | AI / LLM | `GEMINI_API_KEY` | Adapter Ready / Key Required | Uses structured JSON outputs (`gemini-1.5-flash` / `gemini-2.0-flash`). Supports configurable fallback evaluation rules if offline. |
| **OpusClip API** | Video AI Clipping | `OPUSCLIP_API_KEY` | Adapter Ready / Key Required | Official endpoint adapter configured (`/projects`, `/clips`). Surfaces clear "Requires Configuration" state in UI without fake success. |
| **YouTube Data API v3** | Video Publishing | `client_secrets.json` / OAuth | Adapter Ready / OAuth Required | Google OAuth 2.0 flow, token refresh, resumable upload chunking, quota tracking, duplicate prevention. |
| **YouTube Analytics API**| Metrics Tracking | Google OAuth | Adapter Ready / OAuth Required | Daily views, retention, and watch time polling. |
| **Edge-TTS** | Voice Generation | *None (Free & Built-in)*| **OPERATIONAL** | High-fidelity Microsoft neural speech voices (e.g. `en-US-ChristopherNeural`, `en-US-JennyNeural`) with word timing. |
| **FFmpeg 7.1** | Media Engine | Local Binary | **OPERATIONAL** | Installed and detected in system path. 1080x1920 vertical conversion, overlay compositing, audio ducking. |
| **Playwright** | Browser Automation | Chromium Profile | **OPERATIONAL** | Headless and persistent profile automation for creator campaign discovery and rights inspection. |
| **SQLite 3** | Persistence | Local File | **OPERATIONAL** | Fully operational with SQLAlchemy 2.0 ORM engine. |

---

## 2. API Key Configuration & Activation

To configure credentials:
1. Open `.env` (or copy from `.env.example`).
2. Input the respective API keys or OAuth credentials.
3. Access the **Settings & Integrations** dashboard tab to test each connection with live health checks.
