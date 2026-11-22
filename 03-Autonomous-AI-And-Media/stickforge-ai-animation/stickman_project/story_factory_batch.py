"""
story_factory_batch.py
======================
Autonomous 5-Video Daily Production & YouTube Upload Engine for 3D Story Shorts.
- Generates 5 unique story videos with FLUX.1 Cloud AI images + multi-character voices
- Automatically publishes all 5 videos to YouTube Shorts with zero cancellations
"""

import os
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import time
import json
import re
import socket
from datetime import datetime

import story_video_pipeline
import upload_to_youtube
import chrome_session

DONE_STORIES_FILE = "done_stories.txt"


def log(msg, symbol="[*]"):
    print(f"{symbol} [{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def check_internet():
    while True:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            log("INTERNET CONNECTED! Online access active.", "[OK]")
            return True
        except OSError:
            print("\r[SEARCHING] Internet connection ka intezar hai...", end="", flush=True)
            time.sleep(2)


def get_done_stories():
    if not os.path.exists(DONE_STORIES_FILE):
        return set()
    with open(DONE_STORIES_FILE, "r", encoding="utf-8") as f:
        return {line.strip().split("|")[-1].strip().lower() for line in f if line.strip()}


def mark_story_done(topic_title):
    with open(DONE_STORIES_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {topic_title}\n")
    log(f"Story permanently recorded in '{DONE_STORIES_FILE}': {topic_title}", "[DONE]")


def main(daily_count=5):
    os.system("cls" if sys.platform == "win32" else "clear")
    print("=" * 80)
    print("     🎬 3D STORY SHORTS FACTORY: 5 DAILY AUTOMATED UPLOADS")
    print("=" * 80)

    check_internet()

    # Pre-load available story pool
    pool = story_video_pipeline.CURATED_STORY_TEMPLATES
    done_set = get_done_stories()

    available_stories = [s for s in pool if s["topic"].lower() not in done_set]
    if len(available_stories) < daily_count:
        # If pool is cycled, reset filter to allow fresh variations
        available_stories = pool

    log(f"Starting batch production of {daily_count} 3D Story Shorts...", "[BATCH]")

    success_count = 0

    for i in range(min(daily_count, len(available_stories))):
        story = available_stories[i]
        topic = story["topic"]

        print("\n" + "#" * 80)
        log(f"PROCESSING STORY [{i+1}/{daily_count}]: '{story['title']}'", "[STORY]")
        print("#" * 80)

        clean_base = f"story_{int(time.time())}_{i+1}"

        # 1. Produce 3D Story Short
        try:
            v_path, v_title, v_desc, v_tags = story_video_pipeline.produce_story_short(
                story_data=story,
                base_filename=clean_base
            )
        except Exception as e:
            log(f"Render failed for story '{topic}': {e}", "[ERROR]")
            continue

        meta_pkg = {
            "video_path": v_path,
            "title": v_title,
            "description": v_desc,
            "tags": v_tags
        }

        # 2. Upload to YouTube Studio via Chrome
        log(f"Uploading '{v_title}' to YouTube Shorts...", "[UPLOAD]")
        try:
            up_res = upload_to_youtube.upload_short_via_chrome(meta_pkg)
            if up_res == "LIMIT_REACHED":
                log("Daily upload limit reached on YouTube! Pausing batch.", "[LIMIT]")
                break
            
            mark_story_done(topic)
            success_count += 1
            log(f"Video [{success_count}/{daily_count}] Successfully Published!", "[SUCCESS]")
        except Exception as up_err:
            log(f"Upload error: {up_err} (video saved locally in pipeline_output)", "[WARN]")

        # Cooling pause between uploads
        log("Cooldown buffer (10 seconds) before next story...", "[PAUSE]")
        time.sleep(10)

    print("\n" + "=" * 80)
    log(f"BATCH FINISHED! Total {success_count}/{daily_count} Story Videos Live on YouTube!", "[COMPLETE]")
    print("=" * 80)


if __name__ == "__main__":
    count = 5
    if len(sys.argv) > 1:
        try:
            count = int(sys.argv[1])
        except Exception:
            count = 5
    main(daily_count=count)
