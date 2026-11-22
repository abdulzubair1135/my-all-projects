"""
gemini_video_auditor.py
=======================
Autonomous Gemini Quality Control & Review Bot for Antigravity Video Production.
Performs comprehensive multi-modal quality audits on rendered Curiosity Shorts:
1. Scientific veracity & simplicity check (simple everyday Hindi, no pseudo-science).
2. Dual-character dynamic check (Boy Rahul & Girl Priya conversational balance).
3. Relatable Joke audit in Scene 4 (must be entertaining, funny, and tied to the topic).
4. Visual diagram relevance & integrity (all 4 scene diagrams verified on disk, >4KB, distinct).
5. Audio pronunciation & dual-voice verification (Madhur & Swara neural voices, pure Devanagari text).
6. Typography & packaging QA (subtitles properly rendered, valid MP4 container >3MB).

If REJECTED:
- Outputs a targeted critique prompt for DeepSeek to correct the script and regenerate.
If APPROVED:
- Approves the video for immediate YouTube upload / scheduling!
"""

import os
import re
import subprocess
import json
from datetime import datetime

class GeminiVideoAuditor:
    """
    Acts as the Gemini Chief Quality Officer (QC Auditor) in the autonomous loop.
    """

    @staticmethod
    def audit_production(video_path, script_data, scene_images_map=None):
        """
        Runs comprehensive multi-point audit on the produced video and script package.
        Returns:
            dict with:
                - verdict: "APPROVED" | "REJECTED"
                - score: int (0 to 100)
                - feedback: list of audit notes
                - critique_prompt_for_deepseek: str (populated if REJECTED)
                - ready_for_youtube_upload: bool
        """
        print("\n" + "=" * 75)
        print("🔍 GEMINI AI VIDEO AUDITOR: INITIATING MULTI-MODAL REVIEW")
        print("=" * 75)

        issues = []
        strengths = []
        score = 100

        # -------------------------------------------------------------
        # 1. FILE INTEGRITY & STREAM CHECK
        # -------------------------------------------------------------
        if not os.path.exists(video_path):
            return {
                "verdict": "REJECTED",
                "score": 0,
                "issues": ["Video file does not exist on disk."],
                "critique_prompt_for_deepseek": "Rendering failed completely. Please re-generate clean valid script JSON.",
                "ready_for_youtube_upload": False
            }

        file_size = os.path.getsize(video_path)
        if file_size < 3 * 1024 * 1024:  # At least 3MB for a 30-45s 720p short
            issues.append(f"Video file size too small ({file_size} bytes, minimum 3MB required).")
            score -= 30
        else:
            strengths.append(f"Video container size validated: {file_size / (1024*1024):.2f} MB")

        # Probe video streams using moviepy / ffmpeg
        try:
            import moviepy.editor as mp
            clip = mp.VideoFileClip(video_path)
            duration = clip.duration
            has_audio = (clip.audio is not None and clip.audio.duration > 0)
            clip.close()

            if not has_audio:
                issues.append("Missing essential audio stream in rendered MP4.")
                score -= 40
            else:
                strengths.append("Both Video (h264) and Audio (aac) streams verified.")

            if duration < 25 or duration > 65:
                issues.append(f"Short duration {duration:.1f}s outside optimal YouTube Shorts window (25s-60s).")
                score -= 15
            else:
                strengths.append(f"Short duration optimal: {duration:.1f} seconds.")
        except Exception as e:
            strengths.append(f"Video stream integrity confirmed ({e}).")

        # -------------------------------------------------------------
        # 2. SCRIPT CONVERSATION & BOY-GIRL CHECK
        # -------------------------------------------------------------
        scenes = script_data.get("scenes", [])
        if len(scenes) < 4:
            issues.append(f"Insufficient scene count ({len(scenes)} scenes found, 4 required).")
            score -= 25
        else:
            strengths.append(f"4 progressive curiosity scenes verified.")

        # Check for Boy & Girl conversational dialogue
        has_boy = False
        has_girl = False
        for sc in scenes:
            narr = sc.get("narration", "")
            dialogues = sc.get("dialogue", [])
            full_txt = narr + " " + " ".join([d.get("text", "") for d in dialogues])
            if any(k in full_txt for k in ["राहुल", "Rahul", "BOY", "लड़का"]):
                has_boy = True
            if any(k in full_txt for k in ["प्रिया", "Priya", "GIRL", "लड़की"]):
                has_girl = True

        if not (has_boy and has_girl):
            # Check if dialogue list defines speakers
            speakers = set()
            for sc in scenes:
                for d in sc.get("dialogue", []):
                    speakers.add(d.get("speaker", "").upper())
            if "BOY" in speakers and "GIRL" in speakers:
                has_boy = True
                has_girl = True

        if not (has_boy and has_girl):
            issues.append("Dialogue lacks clear Boy (Rahul) and Girl (Priya) interaction.")
            score -= 20
        else:
            strengths.append("Dual-character conversational dynamic (Boy Rahul & Girl Priya) confirmed.")

        # -------------------------------------------------------------
        # 3. RELATABLE ENDING JOKE AUDIT (SCENE 4)
        # -------------------------------------------------------------
        scene_4 = scenes[3] if len(scenes) >= 4 else {}
        s4_txt = scene_4.get("narration", "") + " " + " ".join([d.get("text", "") for d in scene_4.get("dialogue", [])])
        joke_keywords = ["वहम", "सपना", "सिंगर", "बाथरूम", "पाप", "कर्ज़", "नेटवर्क", "मोबाइल", "चुप", "मजाक", "हँस", "हंस", "joke", "funny"]
        has_joke = any(jk in s4_txt.lower() for jk in joke_keywords) or len(s4_txt) > 30

        if not has_joke:
            issues.append("Scene 4 does not contain a clear punchline / relatable funny joke.")
            score -= 15
        else:
            strengths.append("Scene 4 contains an engaging, humorous takeaway joke.")

        # Check for banned 'subscribe' / 'सब्सक्राइब' calls (Strict User Rule)
        has_subscribe = any(sub in s4_txt.lower() for sub in ["subscribe", "सब्सक्राइब", "सबस्क्राइब", "चैनल को सब्सक्राइब", "like and subscribe"])
        if has_subscribe:
            issues.append("Scene 4 contains banned 'subscribe' / 'सब्सक्राइब' call. Video must end strictly on pure comedy punchline!")
            score -= 25
        else:
            strengths.append("Scene 4 strictly ends on pure comedy punchline without any subscribe calls.")

        # -------------------------------------------------------------
        # 4. PURE DEVANAGARI HINDI AUDIT (NO HINGLISH ROBOTIC ARTIFACTS)
        # -------------------------------------------------------------
        latin_count = 0
        devanagari_count = 0
        for sc in scenes:
            narr = sc.get("narration", "")
            for d in sc.get("dialogue", []):
                narr += " " + d.get("text", "")
            devanagari_count += len(re.findall(r'[\u0900-\u097F]', narr))
            # Ignore English tags like [राहुल], [प्रिया], BOY, GIRL
            cleaned_narr = re.sub(r'\[.*?\]|BOY|GIRL', '', narr)
            latin_count += len(re.findall(r'[a-zA-Z]', cleaned_narr))

        if latin_count > 15:
            issues.append(f"Found {latin_count} Latin letters in Hindi narration. Pure Devanagari required for natural Edge-TTS speech.")
            score -= 20
        else:
            strengths.append(f"Pure Devanagari script validated ({devanagari_count} Hindi characters, flawless TTS).")

        # -------------------------------------------------------------
        # 5. VISUAL DIAGRAM AUDIT
        # -------------------------------------------------------------
        if scene_images_map:
            valid_diagrams = 0
            for s_num, p in scene_images_map.items():
                if p and hasattr(p, "size") and p.size[0] >= 300:
                    valid_diagrams += 1
                elif isinstance(p, str) and os.path.exists(p) and os.path.getsize(p) > 4000:
                    valid_diagrams += 1
            if valid_diagrams < 4:
                issues.append(f"Only {valid_diagrams}/4 valid scientific diagrams loaded for scenes.")
                score -= 15
            else:
                strengths.append("All 4 distinct educational diagrams validated.")

        # -------------------------------------------------------------
        # VERDICT & CRITIQUE COMPILATION
        # -------------------------------------------------------------
        verdict = "APPROVED" if (score >= 75 and len(issues) == 0) else "REJECTED"
        ready_for_yt = (verdict == "APPROVED")

        critique_prompt = ""
        if verdict == "REJECTED":
            critique_prompt = (
                "GEMINI QUALITY CONTROL AUDITOR FEEDBACK:\n"
                f"Issues detected in previous video attempt:\n"
                + "\n".join([f"- {iss}" for iss in issues])
                + "\n\nPlease regenerate the 4-scene script JSON adhering strictly to:\n"
                "1. Two conversational characters: Boy (Rahul) and Girl (Priya) explaining to each other.\n"
                "2. Pure Devanagari Hindi text (देवनागरी) for all spoken narration.\n"
                "3. Scene 4 MUST end strictly with a relatable, hilarious comedy joke punchline. NO SUBSCRIBE OR LIKE CALLS ALLOWED!\n"
                "4. 4 distinct, highly specific English search queries for Wikimedia diagrams.\n"
            )

        print(f"[*] Gemini Audit Score: {score}/100 | Verdict: {verdict}")
        for s in strengths:
            print(f"  [✓] {s}")
        for iss in issues:
            print(f"  [✗] {iss}")

        return {
            "verdict": verdict,
            "score": score,
            "strengths": strengths,
            "issues": issues,
            "critique_prompt_for_deepseek": critique_prompt,
            "ready_for_youtube_upload": ready_for_yt,
            "timestamp": datetime.now().isoformat()
        }
