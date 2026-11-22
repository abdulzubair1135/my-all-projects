import os
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel
import edge_tts
from core.config import settings
from core.logger import logger

class VoiceGenerationResult(BaseModel):
    audio_path: str
    subtitles_path: str
    duration_seconds: float
    voice_profile: str
    speed_rate: float
    words_count: int

class VoiceEngine:
    """
    Microsoft Edge-TTS neural voice synthesis, synchronized subtitle generation,
    and EBU R128 (-14 LUFS) audio loudness normalization.
    """

    VOICE_PROFILES = {
        "christopher": "en-US-ChristopherNeural",
        "jenny": "en-US-JennyNeural",
        "guy": "en-US-GuyNeural",
        "aria": "en-US-AriaNeural",
        "ryan": "en-GB-RyanNeural"
    }

    def __init__(self, default_voice: Optional[str] = None):
        self.default_voice = default_voice or settings.VOICE_DEFAULT_PROFILE

    async def generate_speech(
        self,
        text: str,
        output_prefix: str,
        voice_profile: Optional[str] = None,
        speed_rate: float = 1.0,
        normalize_audio: bool = True
    ) -> VoiceGenerationResult:
        """
        Synthesize neural speech, write timed SRT subtitles, and normalize loudness.
        """
        voice = voice_profile or self.default_voice
        # Convert numeric speed rate to edge-tts rate string (e.g. 1.05 -> "+5%")
        rate_percent = int((speed_rate - 1.0) * 100)
        rate_str = f"+{rate_percent}%" if rate_percent >= 0 else f"{rate_percent}%"

        raw_audio_path = settings.OUTPUTS_DIR / f"{output_prefix}_voice_raw.mp3"
        norm_audio_path = settings.OUTPUTS_DIR / f"{output_prefix}_voice.mp3"
        srt_path = settings.OUTPUTS_DIR / f"{output_prefix}_subtitles.srt"

        logger.info(f"Synthesizing voiceover with '{voice}' (rate={rate_str}): {text[:50]}...")

        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate_str)
        submaker = edge_tts.SubMaker()

        # Stream audio and feed boundaries for subtitles
        with open(raw_audio_path, "wb") as f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                    try:
                        submaker.feed(chunk)
                    except Exception:
                        pass

        # Write SRT subtitle file
        srt_content = submaker.get_srt()
        if not srt_content.strip():
            # Fallback basic subtitle block if boundary events were sparse
            srt_content = f"1\n00:00:00,000 --> 00:00:10,000\n{text}\n"
        srt_path.write_text(srt_content, encoding="utf-8")

        final_audio_path = raw_audio_path
        # Normalize audio loudness to standard -14 LUFS using FFmpeg loudnorm
        if normalize_audio:
            try:
                cmd = [
                    settings.FFMPEG_BINARY,
                    "-y",
                    "-i", str(raw_audio_path),
                    "-af", "loudnorm=I=-14:LRA=7:tp=-1",
                    "-c:a", "libmp3lame",
                    "-b:a", "192k",
                    str(norm_audio_path)
                ]
                proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
                if proc.returncode == 0 and norm_audio_path.exists():
                    final_audio_path = norm_audio_path
                    if raw_audio_path.exists():
                        raw_audio_path.unlink()  # Clean temporary raw file
                else:
                    logger.warning(f"Loudnorm filter warning: {proc.stderr.decode(errors='ignore')}")
            except Exception as ex:
                logger.warning(f"Audio normalization skipped: {ex}")

        # Compute duration using ffmpeg
        duration = await self.get_audio_duration(final_audio_path)

        return VoiceGenerationResult(
            audio_path=str(final_audio_path),
            subtitles_path=str(srt_path),
            duration_seconds=duration,
            voice_profile=voice,
            speed_rate=speed_rate,
            words_count=len(text.split())
        )

    async def get_audio_duration(self, audio_file: Path) -> float:
        """Read audio duration using FFmpeg."""
        try:
            cmd = [settings.FFMPEG_BINARY, "-i", str(audio_file)]
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
            # Duration: 00:00:08.45, start:
            output = proc.stderr
            if "Duration:" in output:
                dur_str = output.split("Duration:")[1].split(",")[0].strip()
                h, m, s = dur_str.split(":")
                return float(h) * 3600 + float(m) * 60 + float(s)
        except Exception as e:
            logger.warning(f"Could not parse duration: {e}")
        return 10.0

voice_engine = VoiceEngine()
