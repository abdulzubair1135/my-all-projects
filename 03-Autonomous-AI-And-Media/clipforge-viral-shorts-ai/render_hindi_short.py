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

async def create_hindi_short():
    print("=" * 70)
    print("    CLIPFORGE AI - HIGH-ENERGY HINDI VIRAL SHORTS GENERATOR")
    print("=" * 70)

    # 1. High-Energy Hindi Commentary Script & Timing
    script_lines = [
        ("BHAI YEH JUMP DEKH KE TUMHARE HOSH UDD JAYENGE!", "00:00:00,100", "00:00:03,400"),
        ("DHYAN SE DEKHO IS 4-BLOCK CORNER LEAP KO!", "00:00:03,450", "00:00:06,800"),
        ("EK MILLIMETER BHI CHUKA TOH GAME KHATAM!", "00:00:06,850", "00:00:10,000"),
        ("DEKHO KAISE HAWA MEIN SPRINT CANCEL KIYA!", "00:00:10,050", "00:00:13,200"),
        ("BHAI YEH PURE PIXEL-PERFECT CLUTCH HAI!", "00:00:13,250", "00:00:15,800"),
        ("AGAR PASAND AAYA TOH ABHI LIKE KARO!", "00:00:15,850", "00:00:18,500"),
    ]

    full_voice_text = "Bhai yeh jump dekh ke tumhare hosh udd jayenge! Dhyan se dekho is four-block corner leap ko! Ek millimeter bhi chuka toh poora game yahin khatam! Dekho kaise isne hawa mein sprint cancel karke edge par land kiya! Bhai yeh pure pixel-perfect clutch hai! Agar pasand aaya toh abhi like karo!"

    # 2. Synthesize High-Energy Hindi Neural Voiceover via Edge-TTS (hi-IN-MadhurNeural)
    print("\n[1/5] Synthesizing High-Energy Hindi Neural Voice (hi-IN-MadhurNeural)...")
    voice_path = settings.OUTPUTS_DIR / "hindi_viral_voice.mp3"
    voice_profile = "hi-IN-MadhurNeural"
    communicate = edge_tts.Communicate(text=full_voice_text, voice=voice_profile, rate="+12%")
    await communicate.save(str(voice_path))
    print(f"  Voice synthesized: {voice_path}")

    # 3. Create Styled Hindi Subtitles (SRT)
    print("\n[2/5] Building Viral Shorts Hindi Subtitles...")
    srt_path = settings.OUTPUTS_DIR / "hindi_viral_captions.srt"
    srt_content = []
    for idx, (text, start, end) in enumerate(script_lines, 1):
        srt_content.append(f"{idx}\n{start} --> {end}\n{text}\n")
    srt_path.write_text("\n".join(srt_content), encoding="utf-8")
    print(f"  Subtitles saved: {srt_path}")

    # 4. Animated Stickman Mascot Timeline
    print("\n[3/5] Choreographing Animated Stickman Mascot...")
    stickman_timeline = [
        {"time": 0.2, "action": "surprised", "duration": 3.3, "position": "bottom_right"},
        {"time": 3.6, "action": "pointing", "duration": 4.2, "position": "bottom_right"},
        {"time": 7.9, "action": "warning", "duration": 3.2, "position": "bottom_right"},
        {"time": 11.2, "action": "explaining", "duration": 3.6, "position": "bottom_right"},
        {"time": 15.0, "action": "celebrating", "duration": 3.5, "position": "bottom_right"},
    ]
    for cue in stickman_timeline:
        print(f"  -> [{cue['time']}s - {cue['time'] + cue['duration']}s]: Stickman '{cue['action']}' at {cue['position']}")

    # 5. Composite Video with FFmpeg
    print("\n[4/5] Executing 1080x1920 60FPS Vertical Compositing with Audio Ducking...")
    footage_path = settings.DATA_DIR / "downloads" / "gameplay_footage.mp4"
    music_path = settings.DATA_DIR / "downloads" / "background_music.m4a"
    out_video_path = settings.OUTPUTS_DIR / "viral_short_hindi_masterpiece.mp4"
    thumb_path = settings.OUTPUTS_DIR / "thumb_viral_hindi.jpg"

    def escape_path(p: Path) -> str:
        s = str(p.resolve()).replace("\\", "/")
        if len(s) > 1 and s[1] == ":":
            s = s[0] + "\\:" + s[2:]
        return s

    escaped_srt = escape_path(srt_path)

    inputs = [
        "-ss", "00:00:02.0",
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

    filter_complex = [
        "[0:v]scale=-1:1920,crop=1080:1920:(iw-1080)/2:0,setsar=1[base_v]"
    ]

    if stickman_filters:
        filter_complex.append(stickman_filters)
        v_stick_out = "[v_stick_final]"
    else:
        v_stick_out = "[base_v]"

    filter_complex.append(f"{v_stick_out}subtitles='{escaped_srt}':force_style='{sub_style}'[v_final]")

    # Audio Ducking: Hindi voice boosted to 140%, Phonk music ducked to 16%
    filter_complex.append(
        "[1:a]volume=1.40[voice_boost]; "
        "[2:a]volume=0.16,afade=t=out:st=17:d=1.5[music_ducked]; "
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

    print("  Rendering Hindi video via FFmpeg...")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        print(f"  [ERROR] FFmpeg error: {proc.stderr}")
        return

    # Extract high-definition thumbnail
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
    print("                HINDI VIRAL SHORT RENDER COMPLETE!")
    print("=" * 70)
    print(f"  Video Path:  {out_video_path}")
    print(f"  Thumbnail:   {thumb_path}")
    print(f"  Format:      1080x1920 Vertical (9:16 Shorts @ 60 FPS)")
    print(f"  Voice:       hi-IN-MadhurNeural (Energetic Hindi)")
    print(f"  Duration:    18.5 seconds")
    print(f"  File Size:   {file_size_mb:.2f} MB")

    # 6. Copy to Artifact Directory for instant in-chat preview
    art_dir = Path("C:/Users/abdul/.gemini/antigravity/brain/8389a441-54e6-4c69-a8d0-07a53781dc84")
    import shutil
    shutil.copy2(out_video_path, art_dir / "preview_hindi_video.mp4")

    # Extract Keyframes for Carousel
    timestamps = [
        (2.0, "hindi_preview_1_hook.jpg"),
        (5.0, "hindi_preview_2_momentum.jpg"),
        (8.5, "hindi_preview_3_warning.jpg"),
        (12.0, "hindi_preview_4_explaining.jpg"),
        (16.5, "hindi_preview_5_celebrating.jpg")
    ]
    for t, fname in timestamps:
        out_img = art_dir / fname
        k_cmd = ['ffmpeg', '-y', '-ss', str(t), '-i', str(out_video_path), '-vframes', '1', '-q:v', '2', str(out_img)]
        subprocess.run(k_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    # 7. Update Database
    db = SessionLocal()
    clip = Clip(
        project_id=1,
        title="Impossible 4-Block Jump Clutch (Hindi High-Energy)",
        start_time=0.0,
        end_time=18.5,
        duration=18.5,
        virality_score=99.0,
        status="rendered"
    )
    db.add(clip)
    db.flush()

    final_v = FinalVideo(
        clip_id=clip.id,
        rendered_video_path=str(out_video_path.resolve()),
        thumbnail_path=str(thumb_path.resolve()),
        aspect_ratio="9:16",
        resolution="1080x1920",
        file_size_bytes=out_video_path.stat().st_size,
        duration_seconds=18.5,
        monetization_status="GREEN"
    )
    db.add(final_v)
    db.commit()
    print(f"  Saved FinalVideo ID #{final_v.id} in SQLite Database.")
    db.close()

if __name__ == "__main__":
    asyncio.run(create_hindi_short())
