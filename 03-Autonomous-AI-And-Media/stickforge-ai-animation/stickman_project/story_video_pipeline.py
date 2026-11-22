"""
story_video_pipeline.py
========================
High-Retention 3D Story YouTube Shorts Engine:
1. Story-driven comedy / drama / mystery script featuring:
   - Boy (Rahul) & Girl (Priya) as leads
   - Multiple side characters supported (Papa, Mummy, Teacher, Friend)
2. Unlimited Cloud AI Image Generation via FLUX.1-schnell (720x1280 vertical 3D Pixar style)
3. Dual / Multi-voice Edge-TTS native Hindi synthesis with studio audio mastering
4. Ken Burns dynamic camera motion & crisp Devanagari subtitles (Nirmala UI font)
"""

import os
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import time
import json
import re
import random
import subprocess
import urllib.request
import urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np
import moviepy.editor as mp

OUTPUT_DIR = "pipeline_output"
TEMP_DIR = os.path.join(OUTPUT_DIR, "story_temp")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)
SFX_DIR = "sfx"

# Voice configurations
VOICE_MAP = {
    "boy": {"voice": "hi-IN-MadhurNeural", "rate": "+15%", "name": "राहुल", "color": (255, 220, 50)},
    "rahul": {"voice": "hi-IN-MadhurNeural", "rate": "+15%", "name": "राहुल", "color": (255, 220, 50)},
    "girl": {"voice": "hi-IN-SwaraNeural", "rate": "+15%", "name": "प्रिया", "color": (255, 105, 180)},
    "priya": {"voice": "hi-IN-SwaraNeural", "rate": "+15%", "name": "प्रिया", "color": (255, 105, 180)},
    "papa": {"voice": "hi-IN-GirishNeural", "rate": "+12%", "name": "पापा", "color": (100, 180, 255)},
    "father": {"voice": "hi-IN-GirishNeural", "rate": "+12%", "name": "पापा", "color": (100, 180, 255)},
    "mummy": {"voice": "hi-IN-KavyaNeural", "rate": "+12%", "name": "मम्मी", "color": (255, 140, 100)},
    "mother": {"voice": "hi-IN-KavyaNeural", "rate": "+12%", "name": "मम्मी", "color": (255, 140, 100)},
    "teacher": {"voice": "hi-IN-GirishNeural", "rate": "+12%", "name": "टीचर", "color": (150, 220, 150)},
    "friend": {"voice": "hi-IN-MadhurNeural", "rate": "+16%", "name": "दोस्त", "color": (200, 200, 255)},
    "narrator": {"voice": "hi-IN-MadhurNeural", "rate": "+18%", "name": "कथावाचक", "color": (255, 255, 255)}
}


def get_font(size, bold=True):
    font_paths = [
        r"C:\Windows\Fonts\NirmalaB.ttf" if bold else r"C:\Windows\Fonts\Nirmala.ttf",
        r"C:\Windows\Fonts\Nirmala.ttc",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    ]
    for p in font_paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# FLUX.1 Client Singleton
_flux_client = None

def get_flux_client():
    global _flux_client
    if _flux_client is None:
        try:
            from gradio_client import Client
            print("[*] Connecting to FLUX.1 Cloud AI Image Engine (Zero local GPU load)...")
            _flux_client = Client("black-forest-labs/FLUX.1-schnell")
        except Exception as e:
            print(f"[!] FLUX client init warning: {e}")
    return _flux_client


import chrome_session

def generate_bing_image(prompt, output_path, scene_idx=1, timeout_sec=30):
    """Generates authentic B&W minimalist Stickman comic scene via Microsoft Bing Image Creator."""
    print(f"[*] Scene {scene_idx}: Requesting Bing Cloud Stickman Comic Image...")
    clean_prompt = prompt.replace('"', '').replace("'", '').strip()
    full_prompt = (
        f"minimalist black and white cartoon comic art, clean solid white background, two funny stickman characters: "
        f"a boy stickman on the left and a girl stickman with simple cute ponytail on the right, "
        f"{clean_prompt}, simple clean black ink lines, monochrome doodle comic strip style, "
        f"minimalist stick figures, very minimal subtle color accent, no realistic human faces, pure stickman, masterpiece"
    )

    try:
        page = chrome_session.get_or_open_page("bing.com/images/create", "https://www.bing.com/images/create", reuse=True)
        old_url = page.url

        textarea = page.wait_for_selector("textarea[placeholder*='Describe'], textarea", timeout=7000)
        textarea.click()
        textarea.press("Control+A")
        textarea.press("Backspace")
        textarea.type(full_prompt, delay=3)
        time.sleep(0.4)

        gen_btn = page.wait_for_selector("button:has-text('Generate'), button:has-text('Create'), button.gmbtn__btn", timeout=5000)
        gen_btn.click()

        for _ in range(20):
            time.sleep(1)
            if page.url != old_url and ("/1-" in page.url or "FORM=GENCRE" in page.url or "id=" in page.url):
                break

        for _ in range(int(timeout_sec / 1.5)):
            time.sleep(1.5)
            img_src = page.evaluate("""() => {
                let display = document.querySelector('img.aigc-display__img');
                if (display && display.src && display.naturalWidth > 150) return display.src;
                let thumb = document.querySelector('img.aigc-batch__thumb');
                if (thumb && thumb.src && thumb.naturalWidth > 100) return thumb.src;
                let any_oig = Array.from(document.querySelectorAll('img')).find(i => 
                    i.src && i.src.includes('th.bing.com') && i.src.includes('OIG') && i.naturalWidth > 150
                );
                return any_oig ? any_oig.src : null;
            }""")
            if img_src:
                clean_url = img_src.split("?")[0] + "?pid=ImgGn"
                req = urllib.request.Request(clean_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    with open(output_path, "wb") as f:
                        f.write(resp.read())
                img = Image.open(output_path).convert("RGB")
                img.save(output_path, "JPEG", quality=95)
                print(f"  [+] Bing Stickman Frame {scene_idx} ready: {output_path}")
                return output_path
    except Exception as e:
        print(f"  [!] Bing generator note: {e}")
    return None


def generate_scene_image(prompt, output_path, scene_idx=1):
    """
    Generates a 100% authentic B&W Stickman comic illustration.
    Bing Image Creator (Primary) -> FLUX.1 Cloud AI (Secondary) -> Procedural Comic Card (Failsafe).
    """
    # 1. Primary: Microsoft Bing Image Creator in Chrome
    bing_res = generate_bing_image(prompt, output_path, scene_idx=scene_idx)
    if bing_res and os.path.exists(bing_res) and os.path.getsize(bing_res) > 5000:
        return bing_res

    # 2. Secondary: FLUX.1 Cloud AI
    clean_prompt = prompt.replace('"', '').replace("'", '').strip()
    full_prompt = (
        f"masterpiece, minimalist black and white comic art, plain solid white background, "
        f"two funny stickman characters: a boy stickman on the left and a girl stickman with simple cute ponytail on the right, "
        f"{clean_prompt}, simple clean black ink line art, comic strip doodle style, xkcd meme style, "
        f"pure stick figures, funny expressive doodle, vector clipart, zero realistic faces, high contrast"
    )

    print(f"[*] Scene {scene_idx}: Requesting FLUX.1 Stickman Image...")
    try:
        flux = get_flux_client()
        if flux:
            res, _ = flux.predict(
                prompt=full_prompt,
                seed=random.randint(1, 1000000),
                randomize_seed=True,
                width=1024,
                height=768,
                num_inference_steps=4,
                api_name="/infer"
            )
            res_path = res.get('path') if isinstance(res, dict) else str(res)
            if res_path and os.path.exists(res_path):
                img = Image.open(res_path).convert("RGB")
                img.save(output_path, "JPEG", quality=95)
                print(f"  [+] FLUX.1 Stickman Frame {scene_idx} ready: {output_path}")
                return output_path
    except Exception as e:
        print(f"  [!] FLUX.1 note: {e}")

    # 3. Tertiary Failsafe: Clean Procedural Stickman Illustration
    base = Image.new("RGB", (1024, 768), (255, 255, 255))
    draw = ImageDraw.Draw(base)
    # Draw Boy Stickman on Left
    draw.ellipse([260, 200, 360, 300], outline=(20, 20, 20), width=8)  # Head
    draw.line([310, 300, 310, 520], fill=(20, 20, 20), width=8)       # Body
    draw.line([310, 380, 220, 460], fill=(20, 20, 20), width=8)       # Left arm
    draw.line([310, 380, 400, 440], fill=(20, 20, 20), width=8)       # Right arm
    draw.line([310, 520, 240, 680], fill=(20, 20, 20), width=8)       # Left leg
    draw.line([310, 520, 380, 680], fill=(20, 20, 20), width=8)       # Right leg
    # Draw Girl Stickman with Ponytail on Right
    draw.ellipse([660, 200, 760, 300], outline=(20, 20, 20), width=8)  # Head
    draw.line([760, 230, 810, 210], fill=(255, 42, 133), width=8)     # Pink Ponytail
    draw.ellipse([805, 205, 825, 225], fill=(255, 42, 133))
    draw.line([710, 300, 710, 520], fill=(20, 20, 20), width=8)       # Body
    draw.line([710, 380, 620, 440], fill=(20, 20, 20), width=8)       # Left arm
    draw.line([710, 380, 800, 460], fill=(20, 20, 20), width=8)       # Right arm
    draw.line([710, 520, 640, 680], fill=(20, 20, 20), width=8)       # Left leg
    draw.line([710, 520, 780, 680], fill=(20, 20, 20), width=8)       # Right leg
    base.save(output_path, "JPEG", quality=95)
    return output_path


def synthesize_dialogue_audio(text, voice_id, output_path, rate="+15%"):
    """Synthesizes Edge-TTS audio using designated Indian Hindi neural voice with auto-retries."""
    for attempt in range(3):
        try:
            cmd = [
                "edge-tts",
                "--voice", voice_id,
                "--rate", rate,
                "--text", text,
                "--write-media", output_path
            ]
            res = subprocess.run(cmd, capture_output=True, timeout=25)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
                return True
        except Exception:
            time.sleep(1)
    return False


def render_story_frame(t, duration, raw_img, speaker_name, speaker_color, text_lines, is_punchline=False):
    """Composites 720x1280 Stickman Short with framed comic illustration, speaker badge, and high-contrast subtitles."""
    canvas_w, canvas_h = 720, 1280

    # 1. Clean off-white background
    bg = Image.new("RGB", (canvas_w, canvas_h), (252, 252, 252))

    # 2. Ken Burns Subtle Zoom (1.0 to 1.05)
    zoom = 1.0 + 0.05 * (t / max(duration, 0.1))

    # 3. Punchline camera shake on last scene
    shake_x, shake_y = 0, 0
    if is_punchline and (t > max(0.5, duration - 1.2)):
        decay = max(0.0, 1.0 - (t - (duration - 1.2)) / 1.2)
        shake_mag = int(14 * decay)
        if shake_mag > 0:
            frame_seed = int(t * 24)
            rng = np.random.RandomState(frame_seed)
            shake_x = rng.randint(-shake_mag, shake_mag + 1)
            shake_y = rng.randint(-shake_mag, shake_mag + 1)

    # 4. Center Stickman Illustration
    base_w = 660
    fg_w = int(base_w * zoom)
    scale = fg_w / max(raw_img.width, 1)
    fg_h = int(raw_img.height * scale)
    zoomed_img = raw_img.resize((fg_w, fg_h), Image.Resampling.LANCZOS)

    crop_x = (fg_w - base_w) // 2
    crop_h = min(fg_h, 640)
    cropped = zoomed_img.crop((crop_x, 0, crop_x + base_w, crop_h))

    img_x = (canvas_w - base_w) // 2 + shake_x
    img_y = 90 + shake_y
    bg.paste(cropped, (img_x, img_y))

    draw = ImageDraw.Draw(bg)

    # Minimalist border around Stickman illustration
    draw.rounded_rectangle(
        [img_x - 3, img_y - 3, img_x + base_w + 3, img_y + crop_h + 3],
        radius=18,
        outline=(210, 215, 225),
        width=3
    )

    # 5. Speaker Badge Pill
    badge_label = f"●  {speaker_name}  ●"
    badge_w = max(len(speaker_name) * 32 + 80, 200)
    badge_h = 46
    badge_x = (canvas_w - badge_w) // 2 + shake_x
    badge_y = img_y + crop_h + 35

    draw.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
        radius=23,
        fill=(22, 22, 28),
        outline=speaker_color,
        width=3
    )
    draw.text((canvas_w // 2 + shake_x, badge_y + badge_h // 2), badge_label, fill=speaker_color, font=get_font(22, bold=True), anchor="mm")

    # 6. Subtitle Card Box
    sub_font = get_font(26, bold=True)
    line_height = 42
    total_text_h = len(text_lines[:3]) * line_height
    sub_y1 = badge_y + badge_h + 30
    sub_y2 = sub_y1 + total_text_h + 50

    draw.rounded_rectangle(
        [36 + shake_x, sub_y1, 684 + shake_x, sub_y2],
        radius=22,
        fill=(18, 18, 24),
        outline=speaker_color,
        width=3
    )

    t_y = sub_y1 + 25
    for idx, line in enumerate(text_lines[:3]):
        # Soft shadow
        draw.text((canvas_w // 2 + shake_x + 1, t_y + idx * line_height + 1), line, fill=(0, 0, 0), font=sub_font, anchor="mm")
        # Text
        draw.text((canvas_w // 2 + shake_x, t_y + idx * line_height), line, fill=(255, 255, 255), font=sub_font, anchor="mm")

    return np.array(bg)


CURATED_STORY_TEMPLATES = [
    {
        "topic": "Hostel Me Midnight Ghost Prank",
        "title": "होस्टल में आधी रात का भूत! 👻 #shorts #comedy #funny",
        "description": "राहुल और प्रिया ने मिलकर हॉस्टल में किया ऐसा प्रैंक कि सब डर गए! #shorts #comedy #relatable #hindi",
        "tags": ["shorts", "comedy", "funny", "hostel", "prank", "hindi"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया, आज रात बारह बजे पूरे हॉस्टल की लाइट काट देंगे और सफेद चादर पहनकर सबको डराएंगे!",
                "visual_prompt": "funny 3D cartoon Indian boy with messy hair whispering mischievous prank idea in dark college hostel corridor, Pixar style",
                "sfx": ["whoosh"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "राहुल, आइडिया तो ज़बरदस्त है, लेकिन वार्डन सर ने पकड़ लिया तो सीधा कॉलेज से सस्पेंड हो जाओगे!",
                "visual_prompt": "smart 3D cartoon Indian girl with ponytail smiling nervously holding flashlight in dark hallway, Pixar animation",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "papa",
                "dialogue": "किसको सस्पेंड करवा रहे हो तुम दोनों? ज़रा इधर घूमकर अपना मुंह तो दिखाओ!",
                "visual_prompt": "strict angry Indian warden holding thick register and torch glaring with dramatic shadows, 3D Disney animation",
                "sfx": ["gasp", "record_scratch"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "अरे सर! हम तो भूत भगाने का मंत्र पढ़ रहे थे... ताकि आपको अच्छी नींद आए!",
                "visual_prompt": "funny guilty Indian boy with wide scared eyes giving ridiculous fake salute, comedic expression 3D cartoon",
                "sfx": ["vine_boom"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "हाँ सर, और अब राहुल रातभर जागकर हॉस्टल के सारे बर्तन धोएगा!",
                "visual_prompt": "cute Indian girl laughing and pointing at embarrassed boy washing mountain of dishes in kitchen, funny 3D Pixar render",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "Phone Check by Indian Parents",
        "title": "पापा ने फोन का पासवर्ड मांग लिया! 📱 #shorts #comedy #relatable",
        "description": "जब अचानक घर में फोन का पासवर्ड मांगा गया! देखिए राहुल का क्या हुआ! #shorts #comedy #funny #family",
        "tags": ["shorts", "comedy", "funny", "relatable", "family", "hindi"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "papa",
                "dialogue": "राहुल, ज़रा अपना मोबाइल इधर लाओ, मुझे यूट्यूब पर भजन सुनना है!",
                "visual_prompt": "strict middle-aged Indian father sitting on living room sofa stretching hand out demanding smartphone, 3D Pixar style",
                "sfx": ["dramatic"]
            },
            {
                "scene": 2,
                "speaker": "rahul",
                "dialogue": "पापा, फोन में चार्जिंग नहीं है, और... और स्क्रीन का टच भी खराब हो गया है!",
                "visual_prompt": "sweating nervous Indian teenage boy holding smartphone behind his back with panic eyes, vibrant 3D cartoon animation",
                "sfx": ["gasp"]
            },
            {
                "scene": 3,
                "speaker": "priya",
                "dialogue": "झूठ बोल रहा है पापा! अभी पाँच मिनट पहले तो पूरा चार्ज था और पबजी खेल रहा था!",
                "visual_prompt": "sassy cute Indian younger sister smirking and exposing brother playfully in living room, Pixar character style",
                "sfx": ["pop", "ding"]
            },
            {
                "scene": 4,
                "speaker": "papa",
                "dialogue": "अच्छा! तो अब जल्दी से पासवर्ड बताओ, वरना आज रात का खाना बंद!",
                "visual_prompt": "angry Indian dad with folded arms raising eyebrow sternly, comedic dramatic anime lighting",
                "sfx": ["record_scratch"]
            },
            {
                "scene": 5,
                "speaker": "rahul",
                "dialogue": "पासवर्ड है 'प्रिया सबसे बड़ी चुगलखोर है'... खोल लीजिए पापा!",
                "visual_prompt": "funny brother running away while annoyed sister throws fluffy cushion at him, joyful 3D Pixar comedy ending",
                "sfx": ["thwack", "laugh"]
            }
        ]
    },
    {
        "topic": "Exam Cheating Master Plan",
        "title": "एग्जाम में नकल का मास्टर प्लान! 📝 #shorts #comedy #exam",
        "description": "एग्जाम हॉल में राहुल और प्रिया की खतरनाक प्लानिंग का मजेदार अंत! #shorts #comedy #students #relatable",
        "tags": ["shorts", "comedy", "funny", "exam", "students", "college"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया, अगर क्वेश्चन नंबर तीन का आंसर नहीं आया, तो मैं खांसूँगा, तुम अपनी कॉपी थोड़ा दाईं तरफ खिसका देना!",
                "visual_prompt": "funny Indian student with messy hair whispering secret cheating signals in exam hall, 3D Pixar animation style",
                "sfx": ["whoosh"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "ठीक है राहुल, लेकिन अगर टीचर ने पकड़ लिया तो सीधे एक साल का बैक लगेगा!",
                "visual_prompt": "smart Indian school girl writing exam paper looking sideways with nervous cautious glance, 3D Disney Pixar style",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "teacher",
                "dialogue": "रोल नंबर बयालीस! पिछले दस मिनट से तुम्हारा गला क्यों खराब है? खड़े हो जाओ!",
                "visual_prompt": "strict tall Indian teacher with thick glasses standing right behind student desk glaring, dramatic comedy lighting",
                "sfx": ["boom", "record_scratch"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "सर, वो एग्जाम का पेपर इतना मुश्किल है कि देखते ही मेरी जुबान लड़खड़ा गई!",
                "visual_prompt": "hilarious scared Indian student standing up with innocent smile making funny excuses, colorful 3D cartoon render",
                "sfx": ["gasp"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "सर को बहाने मत सुनाओ राहुल, टीचर के हाथ में तुम्हारी ही पूरी आंसर शीट है!",
                "visual_prompt": "funny classroom scene with all students giggling as teacher hands boy a zero mark red pen sheet, 3D animation",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "First Salary Shopping Drama",
        "title": "पहली सैलरी का सच! 💸 #shorts #comedy #relatable",
        "description": "पहली सैलरी आई और पाँच मिनट में कहाँ चली गई? देखिए मजेदार ड्रामा! #shorts #comedy #money #funny",
        "tags": ["shorts", "comedy", "funny", "relatable", "salary", "hindi"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया! आज मेरी जिंदगी की पहली सैलरी अकाउंट में आ गई! आज जो मांगोगी, वो पार्टी मेरी तरफ से!",
                "visual_prompt": "excited happy Indian young man showing mobile banking notification with glowing golden sparkles, 3D Pixar style",
                "sfx": ["cha_ching"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "वाह राहुल! तो फिर चलो सबसे महंगे कैफे में और ऑर्डर करो पिज्जा, बर्गर और चीज़ केक!",
                "visual_prompt": "delighted stylish Indian girl cheering with joy in modern cafe, vibrant colorful 3D animated scene",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "mummy",
                "dialogue": "राहुल बेटा, घर का किराया, बिजली का बिल और किराने का हिसाब मैंने तुम्हारे मैसेज पर भेज दिया है!",
                "visual_prompt": "loving Indian mother on phone call showing long household shopping bill checklist, funny 3D cartoon render",
                "sfx": ["record_scratch"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "प्रिया... वो पिज्जा और चीज़ केक कैंसिल करो... वेटर भैया, सिर्फ दो कप कटिंग चाय लाना!",
                "visual_prompt": "shocked poor Indian boy checking empty bank balance on phone with dramatic tears, comedic 3D animation",
                "sfx": ["vine_boom"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "कोई बात नहीं राहुल, चाय के पैसे भी तुम ही दोगे, अमीर बनने का शौक जो था!",
                "visual_prompt": "funny cute Indian girl sipping cutting chai from roadside glass laughing at brother, joyful 3D Pixar cartoon",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "Midnight Maggi In Hostel",
        "title": "रात के दो बजे मैगी का ड्रामा! 🍜 #shorts #hostel #comedy",
        "description": "हॉस्टल में रात 2 बजे जब एक पैकेट मैगी पर चार दोस्त टूट पड़े! #shorts #comedy #hostellife #maggi",
        "tags": ["shorts", "comedy", "hostel", "maggi", "funny", "friends"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "रात के दो बज रहे हैं और पेट में भूख से चूहे नहीं, हाथी नाच रहे हैं! चुपचाप मैगी बनाते हैं!",
                "visual_prompt": "hungry Indian college boy sneaking in dark hostel room with electric kettle and noodles pack, 3D Pixar render",
                "sfx": ["whoosh"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "राहुल, खुशबू पूरे फ्लोर पर फैल गई है! अगर रूम नंबर दस वालों को पता चला तो मैगी का एक तिनका भी नहीं बचेगा!",
                "visual_prompt": "worried Indian girl blowing away steam from yellow noodles bowl nervously, colorful 3D cartoon style",
                "sfx": ["gasp"]
            },
            {
                "scene": 3,
                "speaker": "friend",
                "dialogue": "किसकी खुशबू आ रही है भाई? अरे वाह! हमारा सच्चा दोस्त हमारे लिए पार्टी कर रहा है!",
                "visual_prompt": "three hungry Indian college hostel roommates barging through room door with spoons ready, hilarious 3D animation",
                "sfx": ["boom"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "अरे रुको भाई! ये सिर्फ एक पैकेट है... कम से कम मुझे एक चम्मच तो चखने दो!",
                "visual_prompt": "desperate Indian boy protecting small bowl while four hands snatch noodles with forks, chaotic 3D comedy",
                "sfx": ["record_scratch"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "लो हो गया कल्याण! बाउल खाली हो गया राहुल, अब तुम सिर्फ मैगी का मसाला सूंघ कर सो जाओ!",
                "visual_prompt": "empty shiny bowl with sad hungry boy and giggling friends licking spoons, delightful 3D Pixar cartoon ending",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "College Canteen Bill Drama",
        "title": "कैंटीन का बिल कौन देगा? 🥪 #shorts #comedy #college",
        "description": "समोसा खाते वक्त राहुल का बटुआ अचानक गायब! देखिए मजेदार कॉलेज ड्रामा! #shorts #comedy #friends #canteen",
        "tags": ["shorts", "comedy", "college", "canteen", "friends", "hindi"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया, दो प्लेट गरम समोसे और कोल्ड ड्रिंक का ऑर्डर दे दिया है, आज दिल खोलकर खाओ!",
                "visual_prompt": "confident smiling Indian college student sitting at colorful canteen table ordering food, 3D Pixar animation",
                "sfx": ["whoosh"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "वाह राहुल! आज इतना प्यार कैसे उमड़ रहा है? कहीं कोई मतलब तो नहीं छुपा?",
                "visual_prompt": "smart Indian college girl raising eyebrow suspiciously holding crispy samosa plate, Disney Pixar style",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "friend",
                "dialogue": "राहुल भाई, कैंटीन वाले चाचा बोल रहे हैं कि तुम्हारा पिछला तीन महीने का उधार पहले क्लियर करो!",
                "visual_prompt": "funny canteen waiter with long mustache waving huge unpaid bill book at table, comedic 3D animation",
                "sfx": ["record_scratch", "boom"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "प्रिया... अरे मेरी जेब में छेद है, लगता है बटुआ कमरे में ही छूट गया!",
                "visual_prompt": "panicking Indian boy patting empty jean pockets with silly nervous sweat drops, cartoon Pixar style",
                "sfx": ["gasp"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "मुझे पहले ही पता था! चाचा, ये राहुल की घड़ी रख लीजिए, समोसे के पैसे यही से वसूल होंगे!",
                "visual_prompt": "giggling Indian girl taking boy's watch while boy begs canteen owner, joyful 3D Pixar comedy ending",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "Gym Day 1 Morning Alarm",
        "title": "सुबह पाँच बजे जिम का संकल्प! 🏋️ #shorts #comedy #gym",
        "description": "नए साल पर जिम जाने का जोश और सुबह 5 बजे अलार्म का असली सच! #shorts #comedy #relatable #gymfail",
        "tags": ["shorts", "comedy", "gym", "workout", "relatable", "funny"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया, कल से तुम्हारी भाई सिक्स पैक एब्स बनाएगा! सुबह पाँच बजे का अलार्म सेट कर दिया है!",
                "visual_prompt": "enthusiastic Indian boy flexing thin biceps wearing oversized sporty gym jersey, 3D Pixar style",
                "sfx": ["whoosh"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "राहुल, पिछले तीन साल से तुम्हारा हर सोमवार यही बोलकर बिस्तर में निकल जाता है!",
                "visual_prompt": "cute Indian sister smirking with crossed arms pointing at messy bed, vibrant 3D cartoon render",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "mummy",
                "dialogue": "अरे सुबह के दस बज चुके हैं! ये अलार्म पिछले पाँच घंटे से बज रहा है और ये कुंभकर्ण सोया पड़ा है!",
                "visual_prompt": "angry Indian mother standing in bedroom with broom shouting at sleeping boy buried under blanket, comedic 3D Pixar",
                "sfx": ["record_scratch", "gasp"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "मम्मी, बस पाँच मिनट और... सपने में मेरी हैवी डंबल से बाइसेप ट्रेनिंग चल रही है!",
                "visual_prompt": "funny sleepy Indian boy yawning lazily with blanket over head, hilarious comic animation",
                "sfx": ["vine_boom"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "शाबाश राहुल! सपने में ही बॉडी बना लो, जिम की फीस तो बच गई!",
                "visual_prompt": "sister laughing heartily while taking photo of sleeping lazy brother, bright 3D Disney animation",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "Wrong Sticker Sent To Crush",
        "title": "क्रश को गलत मैसेज चला गया! 😱 #shorts #comedy #relatable",
        "description": "जब चैट में 'ओके' की जगह गलत स्टिकर चला जाए! देखिए राहुल का तगड़ा पैनिक! #shorts #comedy #love #chat",
        "tags": ["shorts", "comedy", "relatable", "crush", "chat", "funny"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया! बहुत बड़ा अनर्थ हो गया! मैंने क्रश को 'थैंक यू' की जगह रोने वाला कार्टून स्टिकर भेज दिया!",
                "visual_prompt": "scared Indian teen staring in absolute horror at glowing smartphone screen, 3D Pixar cartoon style",
                "sfx": ["gasp"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "तो तुरंत 'डिलीट फॉर एवरीवन' कर दो ना राहुल, हाथ पर हाथ रखकर क्यों बैठे हो?",
                "visual_prompt": "clever Indian girl snatching phone to fix problem quickly, energetic 3D Pixar animation",
                "sfx": ["whoosh"]
            },
            {
                "scene": 3,
                "speaker": "rahul",
                "dialogue": "जल्दबाजी में मैंने 'डिलीट फॉर मी' दबा दिया! अब वो हमेशा के लिए उसके पास रह गया!",
                "visual_prompt": "comic boy holding head with dramatic tear waterfalls, ultra-expressive funny 3D face",
                "sfx": ["record_scratch", "boom"]
            },
            {
                "scene": 4,
                "speaker": "girl",
                "dialogue": "राहुल, ये स्टिकर क्यों भेजा? क्या तुम मुझसे कुछ कहना चाहते हो?",
                "visual_prompt": "charming cute Indian girl smiling playfully looking at her smartphone notification, colorful 3D animation",
                "sfx": ["cha_ching"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "देखा राहुल! तुम्हारी गलती ने तो सीधे लव स्टोरी शुरू करवा दी, अब जल्दी से मिठाई खिलाओ!",
                "visual_prompt": "sister patting stunned happy brother on back celebrating comedy twist, joyful 3D Pixar ending",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "WiFi Password Drama With Neighbor",
        "title": "पड़ोसी ने वाईफाई पासवर्ड मांग लिया! 📶 #shorts #comedy #padosi",
        "description": "जब पड़ोसी 'सिर्फ एक ईमेल' भेजने के बहाने पूरा वाईफाई उड़ा दे! #shorts #comedy #wifi #relatable",
        "tags": ["shorts", "comedy", "relatable", "wifi", "neighbors", "funny"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "friend",
                "dialogue": "अरे राहुल बेटा, बस दो मिनट के लिए अपना वाईफाई का पासवर्ड दे दो, एक जरूरी ईमेल चेक करना है!",
                "visual_prompt": "smiling middle-aged Indian neighbor uncle standing at door with smartphone in hand, 3D Pixar animation",
                "sfx": ["ding"]
            },
            {
                "scene": 2,
                "speaker": "rahul",
                "dialogue": "हाँ अंकल, पासवर्ड है 'नो पासवर्ड फॉर यू'... लिख लीजिए!",
                "visual_prompt": "polite helpful Indian boy telling password with friendly smile, modern 3D Pixar style",
                "sfx": ["whoosh"]
            },
            {
                "scene": 3,
                "speaker": "priya",
                "dialogue": "राहुल! हमारे राउटर की स्पीड अचानक जीरो क्यों हो गई? कोई पूरा चार-के वीडियो डाउनलोड कर रहा है!",
                "visual_prompt": "shocked Indian girl pointing at blinking red internet router light, dramatic comedic shadows",
                "sfx": ["record_scratch"]
            },
            {
                "scene": 4,
                "speaker": "friend",
                "dialogue": "अरे राहुल, तुम्हारी स्पीड बहुत बढ़िया है! पूरे घर के छह फोन कनेक्ट कर दिए हैं और पूरी फिल्म डाउनलोड हो रही है!",
                "visual_prompt": "neighbor uncle happily relaxing on balcony with multiple phones and tablets streaming, comedic 3D Pixar render",
                "sfx": ["boom"]
            },
            {
                "scene": 5,
                "speaker": "rahul",
                "dialogue": "प्रिया... तुरंत जाकर राउटर का मेन स्विच बंद कर दो, अंकल का जरूरी ईमेल पूरा हो चुका है!",
                "visual_prompt": "funny boy and sister pulling out router cable with mischievous laughs, joyful 3D Pixar ending",
                "sfx": ["laugh"]
            }
        ]
    },
    {
        "topic": "Mummy Ka Belan Radar",
        "title": "मम्मी का फेवरेट कप टूट गया! ☕ #shorts #comedy #mummy",
        "description": "जब घर में गलती से मम्मी का क्रॉकरी कप टूट जाए! देखिए राहुल का बचने का प्लान! #shorts #comedy #family #funny",
        "tags": ["shorts", "comedy", "family", "mummy", "relatable", "funny"],
        "scenes": [
            {
                "scene": 1,
                "speaker": "rahul",
                "dialogue": "प्रिया! क्रिकेट बॉल सीधे आकर मम्मी के चाइना कप पर लग गई... कप के चार टुकड़े हो गए!",
                "visual_prompt": "panicking Indian boy holding broken ceramic tea cup pieces on floor with cricket bat nearby, 3D Pixar style",
                "sfx": ["gasp"]
            },
            {
                "scene": 2,
                "speaker": "priya",
                "dialogue": "हे भगवान राहुल! ये वही कप है जो मम्मी ने शादी के बाद से संभाल कर रखा था! तुम्हारी तो शामत आ गई!",
                "visual_prompt": "terrified cute Indian sister covering mouth with big dramatic eyes, 3D Pixar cartoon style",
                "sfx": ["ding"]
            },
            {
                "scene": 3,
                "speaker": "mummy",
                "dialogue": "रसोई से ये किस चीज के टूटने की आवाज आई? राहुल, ज़रा बाहर निकलना!",
                "visual_prompt": "strict Indian mother holding wooden rolling pin approaching with dramatic anime aura, comedic 3D animation",
                "sfx": ["record_scratch", "boom"]
            },
            {
                "scene": 4,
                "speaker": "rahul",
                "dialogue": "मम्मी वो... बिल्ली आई थी और उसने झपट्टा मार दिया! मैं तो बस कप को बचाने की कोशिश कर रहा था!",
                "visual_prompt": "funny innocent Indian boy making pathetic fake crying face pointing at open kitchen window, 3D Pixar character",
                "sfx": ["vine_boom"]
            },
            {
                "scene": 5,
                "speaker": "priya",
                "dialogue": "हाँ मम्मी, और बिल्ली के हाथ में राहुल का ही क्रिकेट बैट था! अब सच बता दो राहुल!",
                "visual_prompt": "mother raising rolling pin playfully while sister giggles and brother dashes behind sofa, hilarious 3D Pixar comedy ending",
                "sfx": ["laugh"]
            }
        ]
    }
]


def produce_story_short(story_data=None, base_filename=None):
    """
    Produces a complete 3D animated Story YouTube Short from script to MP4.
    """
    if story_data is None:
        story_data = random.choice(CURATED_STORY_TEMPLATES)

    title = story_data.get("title", "मजेदार कहानी! 😂 #shorts #comedy")
    desc = story_data.get("description", "मजेदार कहानी #shorts #comedy #hindi")
    tags = story_data.get("tags", ["shorts", "comedy", "funny", "hindi"])
    scenes = story_data.get("scenes", [])

    print("\n" + "=" * 75)
    print(f"🎬 PRODUCING 3D STORY SHORT: '{title}'")
    print(f"[*] Total Story Scenes: {len(scenes)}")
    print("=" * 75)

    base_name = base_filename if base_filename else f"story_{int(time.time())}"
    scene_clips = []

    for sc in scenes:
        s_num = sc.get("scene", 1)
        speaker_key = sc.get("speaker", "boy").lower()
        cfg = VOICE_MAP.get(speaker_key, VOICE_MAP["boy"])
        dialogue = sc.get("dialogue", "").strip()
        v_prompt = sc.get("visual_prompt", f"cute 3D cartoon scene {s_num}")
        sfx_list = sc.get("sfx", [])

        print(f"\n--- Scene {s_num}/{len(scenes)} [{cfg['name']}]: '{dialogue[:40]}...' ---")

        # 1. Synthesize Voice Audio
        audio_path = os.path.join(TEMP_DIR, f"{base_name}_sc_{s_num}_voice.mp3")
        synthesize_dialogue_audio(dialogue, cfg["voice"], audio_path, rate=cfg["rate"])

        # Measure audio duration
        dur = 3.5
        try:
            from mutagen.mp3 import MP3
            dur = MP3(audio_path).info.length + 0.35  # Natural pause buffer
        except Exception:
            dur = 3.5

        # 2. Generate FLUX.1 Cloud AI Image
        img_path = os.path.join(TEMP_DIR, f"{base_name}_sc_{s_num}_img.jpg")
        generate_scene_image(v_prompt, img_path, scene_idx=s_num)

        # 3. Create Video Clip with Ken Burns Motion
        raw_pil = Image.open(img_path).convert("RGB")
        
        # Word wrap text for subtitles
        words = dialogue.split()
        lines = []
        cur_l = []
        for w in words:
            cur_l.append(w)
            if len(" ".join(cur_l)) >= 22:
                lines.append(" ".join(cur_l))
                cur_l = []
        if cur_l:
            lines.append(" ".join(cur_l))

        is_last_scene = (s_num == len(scenes))

        def make_frame(t, r_img=raw_pil, d=dur, c_name=cfg["name"], c_color=cfg["color"], l_txt=lines, is_punch=is_last_scene):
            return render_story_frame(t, d, r_img, c_name, c_color, l_txt, is_punchline=is_punch)

        clip = mp.VideoClip(make_frame, duration=dur)
        
        # 4. Attach Audio + SFX
        audio_layers = []
        try:
            v_clip = mp.AudioFileClip(audio_path)
            audio_layers.append(v_clip)
        except Exception:
            pass

        # Layer SFX if available
        for sfx_name in sfx_list:
            sfx_file = os.path.join(SFX_DIR, f"{sfx_name}.wav")
            if not os.path.exists(sfx_file):
                sfx_file = os.path.join(SFX_DIR, f"{sfx_name}.mp3")
            if os.path.exists(sfx_file):
                try:
                    s_clip = mp.AudioFileClip(sfx_file).volumex(0.4)
                    audio_layers.append(s_clip)
                except Exception:
                    pass

        if audio_layers:
            clip.audio = mp.CompositeAudioClip(audio_layers)

        scene_clips.append(clip)

    # 5. Concatenate All Scenes
    print("[*] Concatenating story scenes into final composition...")
    final_video = mp.concatenate_videoclips(scene_clips, method="compose")

    # Layer Comedic / Story BGM at 11% volume
    bgm_path = os.path.join(SFX_DIR, "comedy_bgm.wav")
    if not os.path.exists(bgm_path):
        bgm_path = os.path.join(SFX_DIR, "monkeys_spinning.mp3")
    if not os.path.exists(bgm_path):
        bgm_path = os.path.join(SFX_DIR, "sneaky_snitch.mp3")

    if os.path.exists(bgm_path):
        try:
            bgm = mp.AudioFileClip(bgm_path).volumex(0.11)
            if bgm.duration < final_video.duration:
                bgm = mp.afx.audio_loop(bgm, duration=final_video.duration)
            else:
                bgm = bgm.subclip(0, final_video.duration)
            final_video.audio = mp.CompositeAudioClip([final_video.audio, bgm])
        except Exception:
            pass

    out_path = os.path.join(OUTPUT_DIR, f"{base_name}.mp4")
    print(f"[*] Rendering Final Story Short to: {out_path}")
    final_video.write_videofile(
        out_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        ffmpeg_params=["-pix_fmt", "yuv420p"]
    )

    try:
        final_video.close()
        for sc in scene_clips:
            sc.close()
    except Exception:
        pass

    # Save meta package for YouTube Studio
    meta_json = out_path.replace(".mp4", "_meta.json")
    try:
        with open(meta_json, "w", encoding="utf-8") as f_meta:
            json.dump({
                "video_path": out_path,
                "title": title,
                "description": desc,
                "tags": tags,
                "story_data": story_data
            }, f_meta, ensure_ascii=False, indent=2, default=str)
    except Exception:
        pass

    print(f"[SUCCESS] 3D Story Short 100% Ready: {out_path} ({os.path.getsize(out_path) // 1024} KB)")
    return out_path, title, desc, tags


if __name__ == "__main__":
    produce_story_short()
