import os
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from core.config import settings
from core.logger import logger
from core.database import SessionLocal
from core.models import Clip, FinalVideo

class TitleHistoryManager:
    """
    Manages Title Lifecycle and History:
    - Tracks completed titles ("DONE" status)
    - Excludes previously used titles from future candidate lists
    - Advances automatically to next viral titles on subsequent runs
    - Persists state in data/title_history.json and SQLite database
    """

    def __init__(self):
        self.history_file = settings.DATA_DIR / "title_history.json"
        self._ensure_history_file()

    def _ensure_history_file(self):
        if not self.history_file.exists():
            default_state = {
                "version": "1.0",
                "last_updated": None,
                "total_completed": 0,
                "done_history": [],
                "active_queue": []
            }
            try:
                self.history_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.history_file, "w", encoding="utf-8") as f:
                    json.dump(default_state, f, indent=2)
            except Exception as e:
                logger.error(f"Failed to initialize title history file: {e}")

    def _normalize_title(self, title: str) -> str:
        """Strip hashtags, special characters, and lowercase for robust comparison."""
        t = re.sub(r"#\w+", "", title)
        t = re.sub(r"[^\w\s]", "", t)
        return " ".join(t.lower().split())

    def load_history(self) -> Dict[str, Any]:
        self._ensure_history_file()
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Error loading history file: {e}. Reinitializing.")
            self._ensure_history_file()
            return {"version": "1.0", "total_completed": 0, "done_history": [], "active_queue": []}

    def save_history(self, data: Dict[str, Any]):
        data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data["total_completed"] = len(data.get("done_history", []))
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save title history file: {e}")

    def get_done_titles(self) -> List[str]:
        """Returns list of normalized title strings that are marked as DONE."""
        data = self.load_history()
        done = []
        for item in data.get("done_history", []):
            done.append(self._normalize_title(item.get("title", "")))

        # Also check SQLite DB for clips already rendered or published
        try:
            db = SessionLocal()
            clips = db.query(Clip).filter(Clip.status.in_(["rendered", "published"])).all()
            for c in clips:
                norm = self._normalize_title(c.title)
                if norm and norm not in done:
                    done.append(norm)
            db.close()
        except Exception:
            pass

        return done

    def is_title_done(self, title: str) -> bool:
        """Check if a specific title has already been completed."""
        norm = self._normalize_title(title)
        done_list = self.get_done_titles()
        return norm in done_list

    def mark_title_done(
        self,
        title: str,
        script_data: Optional[Dict[str, Any]] = None,
        video_path: Optional[str] = None,
        duration: float = 0.0,
        virality_score: float = 0.0,
        youtube_status: str = "published",
        youtube_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Record completed title into the 'done_history' permanent archive.
        """
        data = self.load_history()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        entry = {
            "id": len(data.get("done_history", [])) + 1,
            "title": title,
            "status": "DONE",
            "completed_at": timestamp,
            "duration_seconds": duration,
            "virality_score": virality_score,
            "video_path": video_path,
            "youtube_status": youtube_status,
            "youtube_url": youtube_url or "https://studio.youtube.com",
            "account": "boyundertheaim@gmail.com",
            "script_hook": script_data.get("hook", "") if script_data else "",
            "script_body": script_data.get("body", "") if script_data else ""
        }

        # Check if already in done_history
        exists = False
        norm = self._normalize_title(title)
        for idx, item in enumerate(data.get("done_history", [])):
            if self._normalize_title(item.get("title", "")) == norm:
                data["done_history"][idx] = entry
                exists = True
                break

        if not exists:
            data.setdefault("done_history", []).append(entry)

        # Remove from active_queue if present
        data["active_queue"] = [
            q for q in data.get("active_queue", [])
            if self._normalize_title(q.get("title", "")) != norm
        ]

        self.save_history(data)
        logger.info(f"Marked Title as DONE in History: '{title}' (Total Completed: {len(data['done_history'])})")
        return entry

    def get_history_summary(self) -> Dict[str, Any]:
        data = self.load_history()
        done = data.get("done_history", [])
        return {
            "total_completed": len(done),
            "last_completed": done[-1] if done else None,
            "history": list(reversed(done))
        }

history_manager = TitleHistoryManager()
