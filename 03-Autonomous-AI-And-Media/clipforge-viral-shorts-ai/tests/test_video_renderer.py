import pytest
import subprocess
from pathlib import Path
from core.config import settings
from engines.video_renderer import video_renderer, RenderJobRequest
from engines.voice_engine import voice_engine

@pytest.fixture(scope="session")
def synthetic_sample_video():
    """Create a temporary 5-second 1280x720 video with tone audio for rendering tests."""
    test_video_path = settings.DATA_DIR / "sample_synthetic_clip.mp4"
    if not test_video_path.exists():
        cmd = [
            settings.FFMPEG_BINARY,
            "-y",
            "-f", "lavfi", "-i", "testsrc=duration=4:size=1280x720:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=1000:duration=4",
            "-c:v", "libx264",
            "-c:a", "aac",
            str(test_video_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert res.returncode == 0
    return test_video_path

@pytest.mark.asyncio
async def test_video_info_parser(synthetic_sample_video):
    info = await video_renderer.get_video_info(synthetic_sample_video)
    assert info["width"] == 1280
    assert info["height"] == 720
    assert info["duration"] >= 3.5
    assert info["has_audio"] is True

@pytest.mark.asyncio
async def test_video_render_pipeline(synthetic_sample_video):
    # 1. Synthesize a quick voiceover
    voice_res = await voice_engine.generate_speech(
        text="Notice how the strategy unfolds here!",
        output_prefix="unit_test_voice",
        normalize_audio=False
    )
    assert Path(voice_res.audio_path).exists()
    assert Path(voice_res.subtitles_path).exists()

    # 2. Render 9:16 vertical video with stickman and voice
    request = RenderJobRequest(
        clip_id="test_render_01",
        source_clip_path=str(synthetic_sample_video),
        voiceover_audio_path=voice_res.audio_path,
        subtitles_srt_path=voice_res.subtitles_path,
        stickman_timeline=[
            {"time": 0.5, "action": "waving", "duration": 1.5, "position": "bottom_right"},
            {"time": 2.0, "action": "surprised", "duration": 1.5, "position": "bottom_right"}
        ],
        aspect_ratio="9:16",
        target_width=1080,
        target_height=1920,
        include_stickman=True,
        include_subtitles=True,
        output_filename="unit_test_rendered.mp4"
    )

    result = await video_renderer.render_video(request)
    assert result.success is True
    assert Path(result.rendered_video_path).exists()
    assert Path(result.thumbnail_path).exists()
    assert result.file_size_bytes > 10000
