"""
live_gemini_reviewer.py
========================
Direct Chrome CDP Automation for Google Gemini (gemini.google.com):
- Uploads the 4 scene proof frames of the rendered 3D short.
- Submits the complete production review prompt.
- Reads Gemini's live evaluation, quality score, and feedback.
"""

import asyncio
import json
import os
import time
import urllib.request
import websockets

CDP_JSON_URL = "http://127.0.0.1:9222/json"

async def review_video_with_chrome_gemini(proof_frames, prompt_text):
    print("\n" + "=" * 75)
    print("🌐 CONNECTING TO CHROME GEMINI (gemini.google.com) FOR LIVE AI AUDIT...")
    print("=" * 75)

    with urllib.request.urlopen(CDP_JSON_URL, timeout=3) as r:
        tabs = json.loads(r.read())

    gem_tab = next((t for t in tabs if "gemini.google.com" in t.get("url", "")), None)
    if not gem_tab:
        raise RuntimeError("Google Gemini tab not found in Chrome! Please keep gemini.google.com open.")

    ws_url = gem_tab["webSocketDebuggerUrl"]
    print(f"[*] Attached to Gemini Tab: {gem_tab['title']} | ID: {gem_tab['id']}")

    async with websockets.connect(ws_url, max_size=30*1024*1024) as ws:
        # 1. Bring Tab to Front
        await ws.send(json.dumps({"id": 1, "method": "Page.bringToFront"}))
        await ws.recv()
        await asyncio.sleep(0.5)

        # 2. Get dropzone coordinates
        js_rect = """
        (() => {
            const dz = document.querySelector('.xap-uploader-dropzone, .chat-container, rich-textarea');
            if (!dz) return null;
            const r = dz.getBoundingClientRect();
            return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_rect, "returnByValue": True}}))
        coords = json.loads(await ws.recv())["result"]["result"]["value"]
        x, y = coords["x"], coords["y"]

        # 3. Attach Proof Frames
        print(f"[*] Uploading {len(proof_frames)} visual proof frames into Gemini...")
        for idx, f_path in enumerate(proof_frames, 1):
            abs_p = os.path.abspath(f_path)
            drag_data = {
                "items": [{"mimeType": "image/png", "data": ""}],
                "files": [abs_p],
                "dragOperationsMask": 1
            }
            await ws.send(json.dumps({"id": 10 + idx*3, "method": "Input.dispatchDragEvent", "params": {"type": "dragEnter", "x": x, "y": y, "data": drag_data}}))
            await ws.recv()
            await ws.send(json.dumps({"id": 11 + idx*3, "method": "Input.dispatchDragEvent", "params": {"type": "dragOver", "x": x, "y": y, "data": drag_data}}))
            await ws.recv()
            await asyncio.sleep(0.2)
            await ws.send(json.dumps({"id": 12 + idx*3, "method": "Input.dispatchDragEvent", "params": {"type": "drop", "x": x, "y": y, "data": drag_data}}))
            await ws.recv()
            print(f"  [+] Attached Frame {idx}: {os.path.basename(abs_p)}")
            await asyncio.sleep(1.0)

        await asyncio.sleep(2.0)

        # 4. Fill Prompt into rich-textarea
        print("[*] Inserting full video review prompt into Gemini...")
        js_fill = f"""
        (() => {{
            const editor = document.querySelector('rich-textarea div[contenteditable="true"], div.ql-editor');
            if (!editor) return false;
            editor.focus();
            
            // Clear placeholder
            editor.innerHTML = '<p>' + {json.dumps(prompt_text)} + '</p>';
            
            // Dispatch input events
            editor.dispatchEvent(new Event('input', {{ bubbles: true }}));
            editor.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return true;
        }})()
        """
        await ws.send(json.dumps({"id": 50, "method": "Runtime.evaluate", "params": {"expression": js_fill, "returnByValue": True}}))
        r_fill = json.loads(await ws.recv())
        print(f"[*] Prompt filled: {r_fill.get('result', {}).get('result', {}).get('value')}")

        await asyncio.sleep(1.5)

        # 5. Click Send Button
        print("[*] Clicking Send button to submit review request to Gemini...")
        js_send = """
        (() => {
            const btn = document.querySelector('button[aria-label="Send message"], button.send-button, [aria-label*="Send"], .send-button');
            if (btn && !btn.disabled) {
                btn.click();
                return true;
            }
            return false;
        })()
        """
        await ws.send(json.dumps({"id": 51, "method": "Runtime.evaluate", "params": {"expression": js_send, "returnByValue": True}}))
        r_send = json.loads(await ws.recv())
        print(f"[*] Send clicked: {r_send.get('result', {}).get('result', {}).get('value')}")

        # 6. Wait for Gemini streaming response to complete
        print("[*] Waiting for Gemini to review the video frames and generate response...")
        last_text = ""
        stable_count = 0

        for second in range(1, 90):
            await asyncio.sleep(2)
            
            js_read = """
            (() => {
                // Get the latest assistant response bubble
                const bubbles = Array.from(document.querySelectorAll('message-content, .message-content, model-response, .model-response-text'));
                if (bubbles.length > 0) {
                    const last = bubbles[bubbles.length - 1];
                    return last.innerText ? last.innerText.trim() : '';
                }
                return '';
            })()
            """
            await ws.send(json.dumps({"id": 100 + second, "method": "Runtime.evaluate", "params": {"expression": js_read, "returnByValue": True}}))
            res = json.loads(await ws.recv())
            curr_text = res.get("result", {}).get("result", {}).get("value", "")

            # Check if text is growing
            if curr_text and len(curr_text) > 100:
                if len(curr_text) == len(last_text):
                    stable_count += 1
                    if stable_count >= 3:  # Text hasn't changed for 6 seconds -> finished!
                        print(f"\n[SUCCESS] Gemini review complete ({len(curr_text)} chars)!")
                        return curr_text
                else:
                    stable_count = 0
                    print(f"  [Gemini Generating...] {len(curr_text)} chars: {curr_text[-80:].replace(chr(10), ' ')}")
                last_text = curr_text
            else:
                print(f"  [Waiting on Gemini...] ({second*2}s)")

        return last_text

def run_live_audit():
    art_dir = r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2"
    frames = [
        os.path.join(art_dir, "goosebumps_100_proof_1.png"),
        os.path.join(art_dir, "goosebumps_100_proof_2.png"),
        os.path.join(art_dir, "goosebumps_100_proof_3.png"),
        os.path.join(art_dir, "goosebumps_100_proof_4.png"),
    ]

    prompt = (
        "Please review our newly produced 3D Neomorphic Hindi Science Short video on "
        "'ठंड या डर में रोंगटे क्यों खड़े होते हैं? (Why Do We Get Goosebumps?)'.\n\n"
        "Attached are the 4 scene frames showing our 3D characters (Rahul on left, Priya on right), "
        "the educational anatomy diagrams, typography, and ending joke.\n\n"
        "DIALOGUE SCRIPT (Devanagari Hindi):\n"
        "Scene 1: राहुल: 'प्रिया, ठंड लगने या डरने पर हमारे रोंगटे यानी गूज़बम्प्स क्यों खड़े हो जाते हैं?'\n"
        "प्रिया: 'राहुल, यह कोई संयोग नहीं, बल्कि हमारे पूर्वजों का लाखों साल पुराना सुरक्षा तंत्र है!'\n\n"
        "Scene 2: राहुल: 'लेकिन यह बाल अपने आप कैसे सीधे खड़े हो जाते हैं?'\n"
        "प्रिया: 'हर बाल की जड़ में एक छोटी मांसपेशी होती है जिसे एरेक्टर पिली कहते हैं, जो खतरे में तुरंत खिंच जाती है!'\n\n"
        "Scene 3: राहुल: 'अच्छा! तो क्या यह पूर्वजों को ठंड से बचाता था?'\n"
        "प्रिया: 'हाँ! घने बालों में हवा रोककर शरीर गर्म रहता था और वो शिकारियों के सामने बड़े दिखते थे!'\n\n"
        "Scene 4: राहुल: 'लेकिन प्रिया, बाल तो चले गए, अब रोंगटे खड़े करके मैं किसको डराऊँ?!'\n"
        "प्रिया: 'किसी को नहीं राहुल, ऐसे दानेदार होकर तुम खुद ही डरी हुई मुर्गी जैसे दिखते हो!'\n\n"
        "PLEASE REVIEW AND PROVIDE:\n"
        "1. Visual Detailing & Characters Feedback (Rahul & Priya neomorphic style, ID badges, shadows, expressions).\n"
        "2. Scientific Accuracy & Simplicity (Arrector pili muscle, evolutionary survival mechanism).\n"
        "3. Humor & Ending Punchline Check (Confirming it ends strictly on the comedy joke with ZERO subscribe calls).\n"
        "4. Overall Quality Score (out of 100) and Verdict: [APPROVED] or [NEEDS_POLISH]."
    )

    result = asyncio.run(review_video_with_chrome_gemini(frames, prompt))
    print("\n" + "=" * 75)
    print("🌟 OFFICIAL GEMINI CHROME AUDIT REPORT:")
    print("=" * 75)
    print(result)
    print("=" * 75)

    # Save to artifact
    out_f = os.path.join(art_dir, "gemini_live_review_result.txt")
    with open(out_f, "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Saved review to: {out_f}")

if __name__ == "__main__":
    run_live_audit()
