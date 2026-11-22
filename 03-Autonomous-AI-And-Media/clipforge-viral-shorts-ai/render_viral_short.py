import os
import sys
import asyncio
import subprocess
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.config import settings
from core.database import SessionLocal, init_db
from core.models import Campaign, Creator, SourceVideo, ClipProject, Clip, FinalVideo
from engines.stickman_engine import stickman_engine
from engines.rights_guardian import monetization_guardian
import edge_tts

async def create_viral_short():
    print("=" * 70)
    print("      CLIPFORGE AI - HIGH-ENERGY VIRAL SHORTS GENERATOR")
    print("=" * 70)

    # 1. High-Energy Commentary Script
    script_lines = [
        ("Wait, did he actually just pull off this IMPOSSIBLE jump?!", "00:00:00,100", "00:00:03,200"),
        ("Watch his momentum on this 4-block corner leap!", "00:00:03,250", "00:00:06,100"),
        ("One single pixel off, and the entire run is DEAD.", "00:00:06,150", "00:00:09,200"),
        ("Notice how he cancels sprint mid-air to land on the edge!", "00:00:09,250", "00:00:13,000"),
        ("That was pure pixel-perfect muscle memory!", "00:00:13,050", "00:00:15,600"),
        ("Drop a like if your hands would be sweating right here!", "00:00:15,650", "00:00:18,500"),
    ]

    full_voice_text = "Wait, did he actually just pull off this impossible jump?! Watch his momentum on this four-block corner leap! One single pixel off, and the entire run is dead. Notice how he cancels sprint mid-air to land exactly on the edge! That was pure pixel-perfect muscle memory! Drop a like if your hands would be sweating right here!"

    # 2. Synthesize High-Energy Neural Voiceover via Edge-TTS
    print("\n[1/5] Synthesizing Hyper-Realistic Neural Voiceover...")
    voice_path = settings.OUTPUTS_DIR / "viral_voice.mp3"
    voice_profile = "en-US-ChristopherNeural"
    communicate = edge_tts.Communicate(text=full_voice_text, voice=voice_profile, rate="+10%")
    await communicate.save(str(voice_path))
    print(f"  Voice synthesized: {voice_path}")

    # 3. Create Styled Viral Shorts Subtitles (SRT with punchy short cards)
    print("\n[2/5] Building Viral Shorts Styled Subtitles...")
    srt_path = settings.OUTPUTS_DIR / "viral_captions.srt"
    srt_content = []
    for idx, (text, start, end) in enumerate(script_lines, 1):
        srt_content.append(f"{idx}\n{start} --> {end}\n{text.upper()}\n")
    srt_path.write_text("\n".join(srt_content), encoding="utf-8")
    print(f"  Subtitles saved: {srt_path}")

    # 4. Animated Stickman Mascot Timeline
    print("\n[3/5] Choreographing Animated Stickman Mascot...")
    stickman_timeline = [
        {"time": 0.2, "action": "surprised", "duration": 3.2, "position": "bottom_right"},
        {"time": 3.5, "action": "pointing", "duration": 4.5, "position": "bottom_right"},
        {"time": 8.2, "action": "warning", "duration": 3.0, "position": "bottom_right"},
        {"time": 11.3, "action": "explaining", "duration": 3.5, "position": "bottom_right"},
        {"time": 15.0, "action": "celebrating", "duration": 3.5, "position": "bottom_right"},
    ]
    for cue in stickman_timeline:
        print(f"  -> [{cue['time']}s - {cue['time'] + cue['duration']}s]: Stickman '{cue['action']}' at {cue['position']}")

    # 5. Composite Video with FFmpeg
    print("\n[4/5] Executing 1080x1920 60FPS Vertical Compositing with Audio Ducking...")
    footage_path = settings.DATA_DIR / "downloads" / "gameplay_footage.mp4"
    music_path = settings.DATA_DIR / "downloads" / "background_music.m4a"
    out_video_path = settings.OUTPUTS_DIR / "viral_short_masterpiece.mp4"
    thumb_path = settings.OUTPUTS_DIR / "thumb_viral_short.jpg"

    # Windows path escape helper
    def escape_path(p: Path) -> str:
        s = str(p.resolve()).replace("\\", "/")
        if len(s) > 1 and s[1] == ":":
            s = s[0] + "\\:" + s[2:]
        return s

    escaped_srt = escape_path(srt_path)

    # Prepare inputs:
    # 0: gameplay video (1920x1080 60fps)
    # 1: voiceover mp3
    # 2: background phonk music
    inputs = [
        "-ss", "00:00:02.0",  # Skip initial seconds for instant parkour action
        "-t", "18.5",
        "-i", str(footage_path),
        "-i", str(voice_path),
        "-i", str(music_path)
    ]

    # Stickman overlay inputs
    current_input_idx = 3
    stickman_inputs, stickman_filters, next_idx = stickman_engine.build_ffmpeg_filters(
        timeline=stickman_timeline,
        video_w=1080,
        video_h=1920,
        mascot_w=240,
        mascot_h=320,
        start_input_index=current_input_idx
    )
    inputs.extend(stickman_inputs)

    # Subtitle Style: Bold yellow with black outline, centered
    sub_style = (
        "FontName=Impact,FontSize=26,"
        "PrimaryColour=&H0000FFFF,SecondaryColour=&H00000000,"
        "OutlineColour=&H00000000,BackColour=&H80000000,"
        "Bold=1,BorderStyle=1,Outline=3,Shadow=2,Alignment=2,MarginV=380"
    )

    # Filtergraph:
    # 1. Crop 1080x1920 center from 1920x1080: scale=-1:1920, crop=1080:1920
    filter_complex = [
        "[0:v]scale=-1:1920,crop=1080:1920:(iw-1080)/2:0,setsar=1[base_v]"
    ]

    # 2. Stickman overlays
    if stickman_filters:
        filter_complex.append(stickman_filters)
        v_stick_out = "[v_stick_final]"
    else:
        v_stick_out = "[base_v]"

    # 3. Subtitles
    filter_complex.append(f"{v_stick_out}subtitles='{escaped_srt}':force_style='{sub_style}'[v_final]")

    # 4. Audio Ducking: Voice boosted to 135%, Phonk music ducked to 18% with fade out
    filter_complex.append(
        "[1:a]volume=1.35[voice_boost]; "
        "[2:a]volume=0.18,afade=t=out:st=17:d=1.5[music_ducked]; "
        "[voice_boost][music_ducked]amix=inputs=2:duration=first:dropout_transition=2[a_final]"
    )

    full_filter = "; ".join(filter_complex)

    cmd = [
        settings.FFMPEG_BINARY,
        "-y",
        *inputs,
        "-filter_complex", full_filter,
        "-map", "[v_final]",
        "-map", "[a_final]",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "19",
        "-r", "60",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", "18.5",
        str(out_video_path)
    ]

    print("  Rendering via FFmpeg...")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        print(f"  [ERROR] FFmpeg error: {proc.stderr}")
        return

    # Extract high-definition thumbnail at peak moment (4.0s)
    thumb_cmd = [
        settings.FFMPEG_BINARY,
        "-y",
        "-ss", "00:00:04.0",
        "-i", str(out_video_path),
        "-vframes", "1",
        "-q:v", "2",
        str(thumb_path)
    ]
    subprocess.run(thumb_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    file_size_mb = out_video_path.stat().st_size / (1024 * 1024)

    print("\n" + "=" * 70)
    print("                    VIRAL SHORT RENDER COMPLETE!")
    print("=" * 70)
    print(f"  Video Path:  {out_video_path}")
    print(f"  Thumbnail:   {thumb_path}")
    print(f"  Format:      1080x1920 Vertical (9:16 Shorts / Reels / TikTok)")
    print(f"  Frame Rate:  60 FPS")
    print(f"  Duration:    18.5 seconds")
    print(f"  File Size:   {file_size_mb:.2f} MB")

    # 6. Monetization Guardian Verification
    print("\n[5/5] Running Monetization Guardian 10-Point Check...")
    guardian_report = monetization_guardian.evaluate_video_candidate(
        campaign_info={
            "external_campaign_id": "CAMP-VIRAL-PARKOUR",
            "commercial_rights_granted": True,
            "youtube_allowed": True,
            "campaign_url": "https://creators.marketplace.local/c/parkour-clutch"
        },
        clip_info={"title": "Impossible 4-Block Minecraft Parkour Clutch"},
        commentary_info={"full_script": full_voice_text, "word_count": len(full_voice_text.split())},
        render_info={
            "include_stickman": True,
            "include_subtitles": True,
            "duration_seconds": 18.5,
            "rendered_video_path": str(out_video_path),
            "duck_original_audio": True
        },
        metadata_info={"title": "Wait For It! Impossible 4-Block Jump Clutch #Shorts"}
    )

    print(f"  Monetization Status: {guardian_report.status}")
    print(f"  Verdict:             {guardian_report.summary_verdict}")

if __name__ == "__main__":
    asyncio.run(create_viral_short())
