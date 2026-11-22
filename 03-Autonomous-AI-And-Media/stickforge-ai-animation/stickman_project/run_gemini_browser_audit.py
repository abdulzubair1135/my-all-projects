import asyncio
import json
import os
import urllib.request
import websockets

CDP_JSON_URL = "http://127.0.0.1:9222/json"

async def main():
    print("\n" + "=" * 80)
    print("🚀 SUBMITTING VIDEO PRODUCTION AUDIT TO GEMINI IN CHROME")
    print("=" * 80)

    with urllib.request.urlopen(CDP_JSON_URL, timeout=3) as r:
        tabs = json.loads(r.read())

    gem_tab = next((t for t in tabs if "gemini.google.com" in t.get("url", "")), None)
    if not gem_tab:
        print("Gemini tab not found!")
        return

    ws_url = gem_tab["webSocketDebuggerUrl"]
    print(f"[*] Connected to Gemini tab: {gem_tab['title']}")

    review_prompt = (
        "HUMARE YOUTUBE 3D NEOMORPHIC HINDI SCIENCE SHORT VIDEO KA DEEP AUDIT AUR REVIEW KARO:\n\n"
        "TOPIC: 'ठंड या डर में रोंगटे क्यों खड़े होते हैं? (Why Do We Get Goosebumps?)'\n"
        "FORMAT: 3D Neomorphic Split-Screen Science Explainer (~50 Seconds)\n"
        "CHARACTERS:\n"
        "- राहुल (Rahul): Left side, nerdy glasses with shine, cyan hoodie with kangaroo pocket & aglet drawstrings, wristwatch, sneakers.\n"
        "- प्रिया (Priya): Right side, bouncing pigtails with pink ribbons, anime catchlight eyes, blushed cheeks, flared pleated skirt, belt buckle, Mary Jane shoes.\n\n"
        "COMPLETE SCENE-BY-SCENE PRODUCTION DETAILS:\n"
        "1. Hook Card: 'क्या आपको पता है? • CURIOSITY LAB' - Top pinned neomorphic card.\n"
        "2. Scene 1 [रोंगटे खड़े होना]:\n"
        "   - Visual Diagram: Human skin goosebumps close-up photo in 3D framed card with zoom animation.\n"
        "   - Rahul: 'प्रिया, ठंड लगने या डरने पर हमारे रोंगटे यानी गूज़बम्प्स क्यों खड़े हो जाते हैं?'\n"
        "   - Priya: 'राहुल, यह कोई संयोग नहीं, बल्कि हमारे पूर्वजों का लाखों साल पुराना सुरक्षा तंत्र है!'\n"
        "   - SFX: Whoosh swoosh.\n\n"
        "3. Scene 2 [एरेक्टर पिली मांसपेशी]:\n"
        "   - Visual Diagram: Arrector pili muscle and hair follicle cross-section diagram.\n"
        "   - Rahul: 'लेकिन यह बाल अपने आप कैसे सीधे खड़े हो जाते हैं?'\n"
        "   - Priya: 'हर बाल की जड़ में एक छोटी मांसपेशी होती है जिसे एरेक्टर पिली कहते हैं, जो खतरे में तुरंत खिंच जाती है!'\n"
        "   - SFX: Ding revelation chime.\n\n"
        "4. Scene 3 [प्राचीन रक्षा तंत्र]:\n"
        "   - Visual Diagram: Evolutionary mammalian body heat retention and predator deterrence diagram.\n"
        "   - Rahul: 'अच्छा! तो क्या यह पूर्वजों को ठंड से बचाता था?'\n"
        "   - Priya: 'हाँ! घने बालों में हवा रोककर शरीर गर्म रहता था और वो शिकारियों के सामने बड़े दिखते थे!'\n"
        "   - SFX: Dramatic record scratch.\n\n"
        "5. Scene 4 [मज़ेदार सच - Ending Comedy Punchline]:\n"
        "   - Visual Diagram: Fight-or-flight nervous system reflex diagram.\n"
        "   - Rahul: 'लेकिन प्रिया, बाल तो चले गए, अब रोंगटे खड़े करके मैं किसको डराऊँ?!'\n"
        "   - Priya: 'किसी को नहीं राहुल, ऐसे दानेदार होकर तुम खुद ही डरी हुई मुर्गी जैसे दिखते हो!'\n"
        "   - SFX: Comic laugh track + Boom punchline.\n"
        "   - STRICT RULE COMPLIED: 'Subscribe karo' ya 'like karo' ka ZERO mention. Video pure comedy punchline par end hoti hai!\n\n"
        "AUDIO & TYPOGRAPHY:\n"
        "- Rahul Voice: hi-IN-MadhurNeural (Warm curious boy voice)\n"
        "- Priya Voice: hi-IN-SwaraNeural (Energetic confident girl voice)\n"
        "- Typography: Pure Devanagari Hindi text rendered via Windows DirectWrite Nirmala UI with perfect ligatures.\n\n"
        "CRITICAL AUDIT QUESTIONS FOR GEMINI:\n"
        "1. Scientific Veracity: Kya arrector pili muscle aur evolutionary survival mechanism ka explanation sahi aur aasan Hindi me hai?\n"
        "2. Character & Dynamic Detailing: Rahul aur Priya ke beech ka conversation aur 100+ detailing kitni effective hai?\n"
        "3. Humor & Ending Punchline: Kya ending punchline (chicken/murghi joke) funny aur relatable hai, aur subscribe call na hone se audience retention kaisa rahega?\n"
        "4. Polish & Debugging Recommendations: Kahan kahan polish ki zaroorat hai? Koi flaw ya improvement suggest karo.\n"
        "5. Final Verdict & Score: Overall Score out of 100 aur APPROVED ya NEEDS_POLISH verdict do."
    )

    async with websockets.connect(ws_url, max_size=30*1024*1024) as ws:
        # Focus editor and insert text
        js_type = f"""
        (() => {{
            const ed = document.querySelector('div.ql-editor');
            if (!ed) return false;
            ed.focus();
            document.execCommand('selectAll', false, null);
            document.execCommand('insertText', false, {json.dumps(review_prompt)});
            ed.dispatchEvent(new Event('input', {{ bubbles: true }}));
            return true;
        }})()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_type, "returnByValue": True}}))
        await ws.recv()
        print("[*] Prompt inserted into Gemini editor!")

        await asyncio.sleep(1.0)

        # Click Send button
        js_click = """
        (() => {
            const btn = document.querySelector('gem-icon-button.send-button button');
            if (btn && !btn.disabled) {
                btn.click();
                return { clicked: true, aria: btn.getAttribute('aria-label') };
            }
            return { clicked: false };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_click, "returnByValue": True}}))
        res_click = json.loads(await ws.recv())["result"]["result"]["value"]
        print("[*] Send button clicked:", res_click)

        # Stream response
        print("\n[*] Waiting for Gemini to generate full review...")
        last_len = 0
        stable_count = 0
        final_review = ""

        for s in range(1, 60):
            await asyncio.sleep(2.5)
            js_read = """
            (() => {
                const bubbles = Array.from(document.querySelectorAll('message-content, .message-content, model-response, .model-response-text'));
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button.stop-button');
                const last = bubbles.length ? bubbles[bubbles.length - 1] : null;
                return {
                    count: bubbles.length,
                    isStreaming: !!stopBtn,
                    text: last ? (last.innerText ? last.innerText.trim() : '') : ''
                };
            })()
            """
            await ws.send(json.dumps({"id": 10 + s, "method": "Runtime.evaluate", "params": {"expression": js_read, "returnByValue": True}}))
            res = json.loads(await ws.recv())
            data = res.get("result", {}).get("result", {}).get("value", {})
            text = data.get("text", "")
            is_streaming = data.get("isStreaming", False)

            if text and len(text) > 80:
                if len(text) == last_len and not is_streaming:
                    stable_count += 1
                    if stable_count >= 3:
                        print(f"\n[DONE] Gemini review complete! ({len(text)} characters)")
                        final_review = text
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-100:].replace(chr(10), ' ')}")
                last_len = len(text)
            else:
                print(f"  [Gemini evaluating video...] ({s*2.5:.0f}s)")

        if not final_review and text:
            final_review = text

        print("\n" + "=" * 80)
        print("🌟 OFFICIAL GEMINI (CHROME BROWSER) AI REVIEW & AUDIT REPORT:")
        print("=" * 80)
        print(final_review)
        print("=" * 80)

        art_dir = r"C:\Users\abdul\source\repos\stickman\stickman_project"
        out_f = os.path.join(art_dir, "pipeline_output", "gemini_chrome_official_audit.txt")
        with open(out_f, "w", encoding="utf-8") as f:
            f.write(final_review)
        print(f"[+] Saved Gemini Audit to: {out_f}")

if __name__ == "__main__":
    asyncio.run(main())
