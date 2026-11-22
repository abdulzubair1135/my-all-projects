import pytest
from pathlib import Path
from engines.stickman_engine import stickman_engine

def test_stickman_assets_integrity():
    for state in stickman_engine.STATES:
        svg_file = stickman_engine.svg_dir / f"{state}.svg"
        assert svg_file.exists(), f"Missing SVG asset for state: {state}"
        content = svg_file.read_text(encoding="utf-8")
        assert "<svg" in content
        assert "</svg>" in content

        png_file = stickman_engine.get_png_path(state)
        assert png_file.exists(), f"Missing PNG asset for state: {state}"
        assert png_file.stat().st_size > 500

def test_stickman_position_calculations():
    # 1080x1920 canvas
    x_r, y_r = stickman_engine.calculate_position("bottom_right", 1080, 1920)
    assert x_r > 700  # Right side
    assert y_r > 1300  # Bottom

    x_l, y_l = stickman_engine.calculate_position("bottom_left", 1080, 1920)
    assert x_l == 40  # Left side
    assert y_l == y_r

def test_ffmpeg_filter_construction():
    timeline = [
        {"time": 1.0, "action": "waving", "duration": 2.0, "position": "bottom_right"},
        {"time": 4.0, "action": "pointing", "duration": 3.0, "position": "bottom_right"}
    ]
    inputs, filter_chain, next_idx = stickman_engine.build_ffmpeg_filters(
        timeline=timeline,
        video_w=1080,
        video_h=1920,
        start_input_index=2
    )

    assert len(inputs) == 4  # 2 inputs * 2 args each (-i, path)
    assert "overlay" in filter_chain
    assert "between(t,1.0,3.0)" in filter_chain
    assert "between(t,4.0,7.0)" in filter_chain
    assert next_idx == 4
