import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.config import settings
from core.database import SessionLocal, init_db
from core.models import Campaign, Creator, SourceVideo, ClipProject, Clip, FinalVideo, Commentary, Animation, Voiceover
from engines.commentary_engine import commentary_engine
from engines.stickman_engine import stickman_engine
from engines.voice_engine import voice_engine
from engines.video_renderer import video_renderer, RenderJobRequest
from engines.rights_guardian import monetization_guardian
from core.logger import logger

async def run_showcase():
    print("=" * 70)
    print("         CLIPFORGE AI - PRODUCTION VIDEO GENERATION PIPELINE")
    print("=" * 70)
    
    init_db()
    db = SessionLocal()
    
    # 1. Prepare Base Campaign & Creator
    print("\n[Step 1/6] Setting up Authorized Creator Campaign...")
    creator = db.query(Creator).filter(Creator.name == "Dr. Marcus Vance").first()
    if not creator:
        creator = Creator(
            name="Dr. Marcus Vance",
            handle="@marcusvancetech",
            platform="youtube",
            verified=True
        )
        db.add(creator)
        db.flush()

    campaign = db.query(Campaign).filter(Campaign.external_campaign_id == "MC-2026-001").first()
    if not campaign:
        campaign = Campaign(
            creator_id=creator.id,
            external_campaign_id="MC-2026-001",
            source_platform="marketplace",
            campaign_name="CyberTech AI & Robotics Showcase 2026",
            reward_per_1k_views=12.50,
            commercial_rights_granted=True,
            youtube_allowed=True,
            status="active"
        )
        db.add(campaign)
        db.flush()
    db.commit()
    print(f"  Campaign: '{campaign.campaign_name}' (Reward: ${campaign.reward_per_1k_views}/1K views)")
    print(f"  Commercial Rights: VERIFIED ({campaign.commercial_rights_granted})")

    # 2. Generate / Prepare Source Video Footage (15 seconds, 1080x1920 vertical)
    print("\n[Step 2/6] Preparing High-Definition 1080x1920 Source Footage...")
    source_footage_path = settings.DATA_DIR / "showcase_source_raw.mp4"
    if not source_footage_path.exists():
        print("  Synthesizing dynamic 1080x1920 source video with background audio...")
        # Create a dynamic high-tech gradient with moving elements and synth audio
        filter_gen = "testsrc=duration=15:size=1080x1920:rate=30"
        cmd = [
            settings.FFMPEG_BINARY, "-y",
            "-f", "lavfi", "-i", filter_gen,
            "-f", "lavfi", "-i", "sine=frequency=220:duration=15",
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-b:a", "128k",
            str(source_footage_path)
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode != 0:
            print(f"FFmpeg error: {proc.stderr.decode(errors='ignore')}")
            return
    print(f"  Source footage ready: {source_footage_path}")

    # 3. Context-Aware Commentary Generation
    print("\n[Step 3/6] Generating Original Context-Aware Commentary Script...")
    script_data = await commentary_engine.generate_script({
        "title": "Quantum Robotics Trajectory Glitch",
        "creator_name": "Dr. Marcus Vance",
        "duration": 15.0
    })
    print(f"  Hook:     \"{script_data.hook}\"")
    print(f"  Intro:    \"{script_data.context_intro}\"")
    print(f"  Reaction: \"{script_data.body_commentary}\"")
    print(f"  Closing:  \"{script_data.closing_statement}\"")
    print(f"  Words:    {script_data.word_count} words")

    # 4. Neural Voiceover & Subtitle Synchronization (Edge-TTS)
    print("\n[Step 4/6] Synthesizing Neural Speech & Generating Subtitles (Edge-TTS)...")
    voice_res = await voice_engine.generate_speech(
        text=script_data.full_script,
        output_prefix="showcase_final",
        voice_profile="en-US-ChristopherNeural",
        speed_rate=1.05,
        normalize_audio=True
    )
    print(f"  Voice Profile: {voice_res.voice_profile}")
    print(f"  Audio File:    {voice_res.audio_path} ({voice_res.duration_seconds:.1f}s)")
    print(f"  Subtitles SRT: {voice_res.subtitles_path}")

    # 5. Animated Stickman Mascot Choreography Timeline
    print("\n[Step 5/6] Building Animated Stickman Mascot Choreography...")
    stickman_timeline = await stickman_engine.create_timeline(
        duration=max(15.0, voice_res.duration_seconds + 1.0),
        script=script_data.full_script
    )
    for cue in stickman_timeline:
        print(f"  -> [{cue['time']}s - {cue['time'] + cue['duration']}s]: Mascot state '{cue['action']}' at {cue['position']}")

    # 6. Production FFmpeg Video Rendering (Vertical 1080x1920)
    print("\n[Step 6/6] Executing FFmpeg 1080x1920 Vertical Video Compositing...")
    render_request = RenderJobRequest(
        clip_id="showcase_clip_01",
        source_clip_path=str(source_footage_path),
        voiceover_audio_path=voice_res.audio_path,
        subtitles_srt_path=voice_res.subtitles_path,
        stickman_timeline=stickman_timeline,
        aspect_ratio="9:16",
        target_width=1080,
        target_height=1920,
        include_stickman=True,
        include_subtitles=True,
        duck_original_audio=True,
        output_filename="clipforge_showcase_final.mp4"
    )

    render_result = await video_renderer.render_video(render_request)
    if not render_result.success:
        print(f"  [ERROR] Video render failed: {render_result.error_message}")
        return

    print("\n" + "=" * 70)
    print("                     VIDEO RENDERING COMPLETE!")
    print("=" * 70)
    print(f"  Output Video:     {render_result.rendered_video_path}")
    print(f"  Thumbnail:        {render_result.thumbnail_path}")
    print(f"  Resolution:       {render_result.resolution} (Vertical 9:16)")
    print(f"  Duration:         {render_result.duration_seconds:.1f} seconds")
    print(f"  File Size:        {render_result.file_size_bytes / (1024 * 1024):.2f} MB")

    # 7. Monetization Guardian Compliance Check
    print("\n[Monetization Guardian] Executing 10-Point Pre-Publication Compliance Verification...")
    guardian_report = monetization_guardian.evaluate_video_candidate(
        campaign_info={
            "external_campaign_id": campaign.external_campaign_id,
            "commercial_rights_granted": campaign.commercial_rights_granted,
            "youtube_allowed": campaign.youtube_allowed,
            "campaign_url": campaign.campaign_url
        },
        clip_info={"title": "Quantum Robotics Trajectory Glitch"},
        commentary_info={"full_script": script_data.full_script, "word_count": script_data.word_count},
        render_info={
            "include_stickman": True,
            "include_subtitles": True,
            "duration_seconds": render_result.duration_seconds,
            "rendered_video_path": render_result.rendered_video_path,
            "duck_original_audio": True
        },
        metadata_info={"title": "Watch closely what happens next! Quantum Robotics Glitch #Shorts"}
    )

    print(f"  Compliance Verdict: {guardian_report.status}")
    print(f"  Publishable:        {guardian_report.is_publishable}")
    print(f"  Summary:            {guardian_report.summary_verdict}")
    for idx, check in enumerate(guardian_report.checks, 1):
        status_symbol = "[PASS]" if check.passed else "[FAIL]"
        print(f"    {idx:2d}. {status_symbol} {check.check_name}: {check.detail}")

    # Record in Database
    clip = Clip(
        project_id=1,
        title="Quantum Robotics Trajectory Glitch",
        start_time=0.0,
        end_time=render_result.duration_seconds,
        duration=render_result.duration_seconds,
        virality_score=92.0,
        status="rendered"
    )
    # Check project
    proj = db.query(ClipProject).first()
    if not proj:
        src = SourceVideo(title="Marcus Vance Showcase", url="https://youtube.com/watch?v=demo")
        db.add(src)
        db.flush()
        proj = ClipProject(campaign_id=campaign.id, source_video_id=src.id, status="completed")
        db.add(proj)
        db.flush()
    clip.project_id = proj.id
    db.add(clip)
    db.flush()

    final_vid = FinalVideo(
        clip_id=clip.id,
        rendered_video_path=render_result.rendered_video_path,
        thumbnail_path=render_result.thumbnail_path,
        aspect_ratio="9:16",
        resolution="1080x1920",
        file_size_bytes=render_result.file_size_bytes,
        duration_seconds=render_result.duration_seconds,
        monetization_status=guardian_report.status,
        guardian_checks_json=json.dumps([c.model_dump() for c in guardian_report.checks])
    )
    db.add(final_vid)
    db.commit()
    print(f"\n  Saved video record to SQLite database: FinalVideo ID #{final_vid.id}")
    db.close()

if __name__ == "__main__":
    asyncio.run(run_showcase())
