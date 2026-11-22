import asyncio
from pathlib import Path
import sys

# Ensure root path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from integrations.brave_youtube_uploader import brave_youtube_uploader
from core.config import settings

async def main():
    print("=" * 60)
    print("TESTING DIRECT YOUTUBE UPLOAD VIA BRAVE BROWSER")
    print("Channel: Boy under The aim (boyundertheaim@gmail.com)")
    print("=" * 60)

    # Pick one of the rendered videos
    video_file = settings.OUTPUTS_DIR / "viral_short_the_world_record_clutch_that.mp4"
    if not video_file.exists():
        video_file = settings.OUTPUTS_DIR / "autonomous_viral_latest.mp4"

    title = "The World Record Clutch That Left The Streamer Speechless #Shorts"
    desc = (
        "He was one single frame away from losing his 500-day hardcore streak!\n\n"
        "Watch his flick reaction right at the corner—he water-buckets the edge while falling at terminal velocity to completely negate all fall damage!\n\n"
        "#Shorts #Minecraft #Gaming #Clutch #WorldRecord"
    )

    print(f"Uploading file: {video_file.name} ({video_file.stat().st_size / (1024*1024):.1f} MB)...")
    res = await brave_youtube_uploader.upload_to_youtube_studio(
        video_path=video_file,
        title=title,
        description=desc,
        visibility="public",
        headless=False
    )

    print("\nUPLOAD RESULT:")
    print(f"Success : {res.success}")
    print(f"Status  : {res.status}")
    print(f"URL     : {res.video_url}")
    print(f"Message : {res.message}")

if __name__ == "__main__":
    asyncio.run(main())
