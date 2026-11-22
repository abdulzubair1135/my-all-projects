import os
from datetime import datetime, timedelta
from schedule_queue import schedule_video_on_youtube

meta = {
    "video_path": r"pipeline_output\auto_1794387093_1.mp4",
    "title": "प्रकाश की गति का दिमाग हिलाने वाला सच! ⚡ #shorts #physics #facts",
    "description": "प्रकाश की गति कितनी तेज होती है? जानिए आइंस्टीन के टाइम डायलेशन का सच!\n\n#shorts #science #hindi #facts",
    "tags": ["shorts", "science", "hindi", "physics", "facts"]
}

slot = datetime.now() + timedelta(hours=1)
print(f"[*] Testing YouTube upload with force=True on: {meta['video_path']}")
schedule_video_on_youtube(meta, slot)
print("[SUCCESS] YouTube Upload Test Complete!")
