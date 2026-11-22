import asyncio
import sys
from pathlib import Path

# Ensure root path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from integrations.brave_youtube_uploader import brave_youtube_uploader
from core.history_tracker import history_manager
from core.config import settings
from core.logger import logger

# The final video to reach 5/5
queue = [
    {
        "file": settings.OUTPUTS_DIR / "autonomous_viral_latest.mp4",
        "title": "Why 99% of Gamers Fail This Single Block Jump #Shorts",
        "desc": "Stop scrolling! 99% of players fail this jump on their first 100 tries!\n\nNotice how the ceiling slab forces you to delay your spacebar tap until the very last frame of the block!\n\n#Shorts #Minecraft #Gaming #Challenge #Clutch",
        "duration": 35.5
    }
]

async def upload_final_two():
    print("=" * 70, flush=True)
    print("STRICT SEQUENTIAL BATCH UPLOADER: FINAL VIDEO 5/5", flush=True)
    print("Target Channel: Boy under The aim (boyundertheaim@gmail.com)", flush=True)
    print("Strict Constraint: NEVER advance until video is 100% uploaded & verified!", flush=True)
    print("=" * 70, flush=True)

    completed = []

    for idx, item in enumerate(queue, 1):
        f = item["file"]
        t = item["title"]

        if not f.exists():
            print(f"Skipping {t} - file not found at {f}", flush=True)
            continue

        print(f"\n=======================================================", flush=True)
        print(f"[{idx}/2] INITIATING STRICT UPLOAD: '{t}'", flush=True)
        print(f"File: {f.name} ({f.stat().st_size / (1024*1024):.1f} MB)", flush=True)
        print(f"=======================================================", flush=True)

        res = await brave_youtube_uploader.upload_to_youtube_studio(
            video_path=f,
            title=t,
            description=item["desc"],
            visibility="public",
            headless=False
        )

        if not res.success:
            print(f"\nERROR: Upload for '{t}' failed! Reason: {res.message}", flush=True)
            print("Halting queue immediately as per strict constraint.", flush=True)
            break

        print(f"\nSUCCESS [{idx}/2]: '{t}' is 100% uploaded and verified on YouTube Studio!", flush=True)
        print(f"Live URL: {res.video_url}", flush=True)

        # Mark as done in permanent history
        history_manager.mark_title_done(
            title=t,
            duration=item["duration"],
            virality_score=97.5,
            video_path=str(f),
            youtube_url=res.video_url or "https://studio.youtube.com",
            script_data={"hook": t, "body": item["desc"]}
        )
        print(f"Recorded '{t}' as DONE in title history archive.", flush=True)
        completed.append({"title": t, "url": res.video_url})

        if idx < len(queue):
            print("\nWaiting 6 seconds before next video...", flush=True)
            await asyncio.sleep(6)

    print("\n" + "=" * 70, flush=True)
    print(f"BATCH COMPLETE: {len(completed)}/2 VIDEOS SUCCESSFULLY UPLOADED & VERIFIED!", flush=True)
    print("=" * 70, flush=True)

if __name__ == "__main__":
    asyncio.run(upload_final_two())
