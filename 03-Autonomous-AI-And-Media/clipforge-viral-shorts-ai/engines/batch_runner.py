import os
import sys
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.config import settings
from core.logger import logger
from engines.autonomous_agent import autonomous_agent
from core.history_tracker import history_manager

class BatchVideoPublisher:
    """
    Executes an autonomous batch of N videos:
    - Generates 5 videos sequentially
    - Each video uses the NEXT unused title from DeepSeek (no repeats)
    - BrianNeural English voiceover (30-40 seconds)
    - 60FPS 1080x1920 vertical format with subtitles & Stickman
    - Uploads each to YouTube Studio via Brave Browser (boyundertheaim@gmail.com)
    - Archives each to Done History
    """

    def __init__(self, target_count: int = 5):
        self.target_count = target_count
        self.results = []

    def log(self, msg: str):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{ts}] [BATCH-PUBLISHER] {msg}"
        print(entry)
        try:
            with open(settings.LOGS_DIR / "batch_publisher.log", "a", encoding="utf-8") as f:
                f.write(entry + "\n")
        except Exception:
            pass

    async def run_batch(self, auto_upload: bool = True) -> List[Dict[str, Any]]:
        self.log("=" * 70)
        self.log(f"STARTING 5-VIDEO AUTONOMOUS BATCH PIPELINE")
        self.log(f"Target: {self.target_count} Videos -> Generate -> Render -> YouTube Upload")
        self.log(f"Account: boyundertheaim@gmail.com | Browser: Brave")
        self.log("=" * 70)

        for i in range(1, self.target_count + 1):
            self.log(f"\n========================================================")
            self.log(f"PROCESSING VIDEO {i} of {self.target_count}")
            self.log(f"========================================================")

            try:
                # Run complete cycle with Multi-Niche Diversity
                report = await autonomous_agent.run_full_autonomous_cycle(
                    topic="Multi-Niche Viral Diversity",
                    auto_upload=auto_upload
                )

                self.results.append({
                    "batch_index": i,
                    "status": report.get("status"),
                    "title": report.get("selected_script", {}).get("title"),
                    "video_path": report.get("video_path"),
                    "duration": report.get("duration_seconds"),
                    "youtube_status": report.get("youtube_status"),
                    "youtube_url": report.get("youtube_url")
                })

                yt_status = report.get("youtube_status")
                self.log(f"Video {i}/{self.target_count} Finished: Status = {report.get('status')}")
                self.log(f"Title: {report.get('selected_script', {}).get('title')}")
                self.log(f"File: {report.get('video_path')}")
                self.log(f"YouTube Upload Status: {yt_status}")

                # Strict User Constraint: Do NOT advance to next video if current upload didn't succeed
                if auto_upload and yt_status != "published":
                    self.log(f"[STRICT CONSTRAINT HALT] Video #{i} was NOT published (Status: {yt_status}).")
                    if yt_status == "daily_limit_reached":
                        self.log("[NOTICE] YouTube channel has reached its 24-hour daily upload limit quota. Verify channel or resume tomorrow.")
                    self.log("Stopping batch runner immediately. Will NOT proceed to next video.")
                    break

                # Small delay between batch items
                if i < self.target_count:
                    self.log(f"Waiting 5 seconds before advancing to video #{i+1}...")
                    await asyncio.sleep(5)

            except Exception as e:
                self.log(f"ERROR on Video #{i}: {e}")
                logger.error(f"Batch item {i} failed: {e}", exc_info=True)
                self.results.append({
                    "batch_index": i,
                    "status": "ERROR",
                    "error": str(e)
                })

        self.log("\n" + "=" * 70)
        self.log(f"BATCH RUN COMPLETED! Total Done: {len(self.results)} Videos")
        summary = history_manager.get_history_summary()
        self.log(f"Total Titles in DONE History: {summary['total_completed']}")
        self.log("=" * 70)

        return self.results

batch_publisher = BatchVideoPublisher(target_count=5)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=5, help="Number of videos to generate and upload")
    parser.add_argument("--skip-upload", action="store_true", help="Render only without triggering browser upload")
    args = parser.parse_args()

    batch_publisher.target_count = args.count
    asyncio.run(batch_publisher.run_batch(auto_upload=not args.skip_upload))
