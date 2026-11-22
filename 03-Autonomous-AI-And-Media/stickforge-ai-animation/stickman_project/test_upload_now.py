import upload_to_youtube

meta = {
    "video_path": r"pipeline_output\auto_1794387093_1.mp4",
    "title": "प्रकाश की गति का दिमाग हिलाने वाला सच! ⚡ #shorts #physics #facts",
    "description": "प्रकाश की गति कितनी तेज होती है? जानिए आइंस्टीन के टाइम डायलेशन का सच!\n\n#shorts #science #hindi #facts",
    "tags": ["shorts", "science", "hindi", "physics", "facts"]
}

print("[*] Running upload_short_via_chrome on approved video...")
res = upload_to_youtube.upload_short_via_chrome(meta)
print("Upload result:", res)
