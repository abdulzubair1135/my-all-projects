import asyncio
import json
import os
import time
import urllib.request
import websockets

CDP_JSON_URL = "http://127.0.0.1:9222/json"

async def main():
    print("\n" + "=" * 80)
    print("🚀 LAUNCHING CLEAN GEMINI CHROME LIVE AUDIT PIPELINE")
    print("=" * 80)

    # 1. Connect to Gemini tab
    with urllib.request.urlopen(CDP_JSON_URL, timeout=3) as r:
        tabs = json.loads(r.read())

    gem_tab = next((t for t in tabs if "gemini.google.com" in t.get("url", "")), None)
    if not gem_tab:
        print("Gemini tab not found!")
        return

    ws_url = gem_tab["webSocketDebuggerUrl"]
    print(f"[*] Connected to Gemini: {gem_tab['title']}")

    async with websockets.connect(ws_url, max_size=30*1024*1024) as ws:
        # 2. Reload to fresh state
        print("[*] Navigating to fresh Gemini chat: https://gemini.google.com/app ...")
        await ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": "https://gemini.google.com/app"}}))
        await ws.recv()
        await asyncio.sleep(4.0)

        # 3. Bring to front
        await ws.send(json.dumps({"id": 2, "method": "Page.bringToFront"}))
        await ws.recv()
        await asyncio.sleep(0.5)

        # 4. Get dropzone coordinates
        js_rect = """
        (() => {
            const dz = document.querySelector('.xap-uploader-dropzone, .chat-container, rich-textarea');
            if (!dz) return null;
            const r = dz.getBoundingClientRect();
            return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
        })()
        """
        await ws.send(json.dumps({"id": 3, "method": "Runtime.evaluate", "params": {"expression": js_rect, "returnByValue": True}}))
        coords = json.loads(await ws.recv())["result"]["result"]["value"]
        x, y = coords["x"], coords["y"]
        print(f"[*] Dropzone center: ({x}, {y})")

        # 5. Drop the 4 scene proof images
        art_dir = r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2"
        proof_frames = [
            os.path.join(art_dir, "goosebumps_100_proof_1.png"),
            os.path.join(art_dir, "goosebumps_100_proof_2.png"),
            os.path.join(art_dir, "goosebumps_100_proof_3.png"),
            os.path.join(art_dir, "goosebumps_100_proof_4.png"),
        ]

        print(f"[*] Dropping {len(proof_frames)} high-res 720p proof frames into Gemini...")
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
            await asyncio.sleep(0.15)
            await ws.send(json.dumps({"id": 12 + idx*3, "method": "Input.dispatchDragEvent", "params": {"type": "drop", "x": x, "y": y, "data": drag_data}}))
            await ws.recv()
            print(f"  [+] Scene Frame {idx} attached: {os.path.basename(abs_p)}")
            await asyncio.sleep(0.8)

        await asyncio.sleep(1.5)

        # 6. Type the review prompt into rich-textarea
        prompt = (
            "Please audit our 3D Neomorphic Hindi Science Short on 'ठंड या डर में रोंगटे क्यों खड़े होते हैं? (Why Do We Get Goosebumps?)'.\\n\\n"
            "Attached are the 4 scene frames showing our 3D characters (Rahul on left with hoodie & nerd glasses, Priya on right with pigtails & pleated skirt), the educational anatomy diagrams, typography, and ending joke.\\n\\n"
            "DIALOGUE SCRIPT (Devanagari Hindi):\\n"
            "Scene 1: [रोंगटे खड़े होना]\\n"
            "राहुल: 'प्रिया, ठंड लगने या डरने पर हमारे रोंगटे यानी गूज़बम्प्स क्यों खड़े हो जाते हैं?'\\n"
            "प्रिया: 'राहुल, यह कोई संयोग नहीं, बल्कि हमारे पूर्वजों का लाखों साल पुराना सुरक्षा तंत्र है!'\\n\\n"
            "Scene 2: [एरेक्टर पिली मांसपेशी]\\n"
            "राहुल: 'लेकिन यह बाल अपने आप कैसे सीधे खड़े हो जाते हैं?'\\n"
            "प्रिया: 'हर बाल की जड़ में एक छोटी मांसपेशी होती है जिसे एरेक्टर पिली कहते हैं, जो खतरे में तुरंत खिंच जाती है!'\\n\\n"
            "Scene 3: [प्राचीन रक्षा तंत्र]\\n"
            "राहुल: 'अच्छा! तो क्या यह पूर्वजों को ठंड से बचाता था?'\\n"
            "प्रिया: 'हाँ! घने बालों में हवा रोककर शरीर गर्म रहता था और वो शिकारियों के सामने बड़े दिखते थे!'\\n\\n"
            "Scene 4: [मज़ेदार सच - Joke Punchline without any subscribe call]\\n"
            "राहुल: 'लेकिन प्रिया, बाल तो चले गए, अब रोंगटे खड़े करके मैं किसको डराऊँ?!'\\n"
            "प्रिया: 'किसी को नहीं राहुल, ऐसे दानेदार होकर तुम खुद ही डरी हुई मुर्गी जैसे दिखते हो!'\\n\\n"
            "PLEASE REVIEW AND PROVIDE:\\n"
            "1. Visual Detailing & Characters Feedback (Rahul & Priya neomorphic style, ID badges, shadows, expressions).\\n"
            "2. Scientific Accuracy & Simplicity (Arrector pili muscle, evolutionary survival mechanism).\\n"
            "3. Humor & Ending Punchline Check (Confirming it ends strictly on the comedy joke with ZERO subscribe calls).\\n"
            "4. Overall Quality Score (out of 100) and Verdict: [APPROVED] or [NEEDS_POLISH]."
        )

        print("[*] Typing audit prompt into editor...")
        js_type = f"""
        (() => {{
            const ed = document.querySelector('div.ql-editor');
            if (!ed) return false;
            ed.focus();
            document.execCommand('selectAll', false, null);
            document.execCommand('insertText', false, {json.dumps(prompt)});
            ed.dispatchEvent(new Event('input', {{ bubbles: true }}));
            return true;
        }})()
        """
        await ws.send(json.dumps({"id": 50, "method": "Runtime.evaluate", "params": {"expression": js_type, "returnByValue": True}}))
        await ws.recv()

        await asyncio.sleep(1.0)

        # 7. Click Send Message Button
        print("[*] Submitting audit request to Gemini...")
        js_send = """
        (() => {
            const btn = document.querySelector('gem-icon-button.send-button button');
            if (btn && !btn.disabled) {
                btn.click();
                return { clicked: true, aria: btn.getAttribute('aria-label') };
            }
            return { clicked: false };
        })()
        """
        await ws.send(json.dumps({"id": 51, "method": "Runtime.evaluate", "params": {"expression": js_send, "returnByValue": True}}))
        res_send = json.loads(await ws.recv())["result"]["result"]["value"]
        print("Send response:", res_send)

        # 8. Stream & Capture Gemini's full review
        print("\n[*] Streaming Gemini live review response...")
        last_text = ""
        stable_count = 0

        for cycle in range(1, 60):
            await asyncio.sleep(2.5)
            js_read = """
            (() => {
                const bubbles = Array.from(document.querySelectorAll('message-content, .message-content, model-response, .model-response-text'));
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button.stop-button');
                const last = bubbles.length ? bubbles[bubbles.length - 1] : null;
                return {
                    bubbleCount: bubbles.length,
                    isStreaming: !!stopBtn,
                    text: last ? (last.innerText ? last.innerText.trim() : '') : ''
                };
            })()
            """
            await ws.send(json.dumps({"id": 100 + cycle, "method": "Runtime.evaluate", "params": {"expression": js_read, "returnByValue": True}}))
            res = json.loads(await ws.recv())
            data = res.get("result", {}).get("result", {}).get("value", {})
            text = data.get("text", "")
            is_streaming = data.get("isStreaming", False)

            if text and len(text) > 80:
                if len(text) == len(last_text) and not is_streaming:
                    stable_count += 1
                    if stable_count >= 3:
                        print(f"\n[SUCCESS] Gemini official review finished ({len(text)} characters)!")
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-100:].replace(chr(10), ' ')}")
                last_text = text
            else:
                print(f"  [Gemini thinking...] ({cycle*2.5:.0f}s)")

        print("\n" + "=" * 80)
        print("🌟 OFFICIAL GEMINI CHROME AI AUDIT REPORT:")
        print("=" * 80)
        print(last_text)
        print("=" * 80)

        out_f = os.path.join(art_dir, "gemini_chrome_official_review.txt")
        with open(out_f, "w", encoding="utf-8") as f:
            f.write(last_text)
        print(f"[+] Saved Gemini review to: {out_f}")

if __name__ == "__main__":
    asyncio.run(main())
