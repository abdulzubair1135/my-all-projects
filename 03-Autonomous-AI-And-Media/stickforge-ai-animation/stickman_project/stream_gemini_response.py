import urllib.request
import json
import asyncio
import websockets
import time

async def send_and_stream():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"], max_size=30*1024*1024) as ws:
        # Click the send button
        js_click = """
        (() => {
            const btn = document.querySelector('button[aria-label="Send message"], gem-icon-button.send-button button');
            if (btn && !btn.disabled) {
                btn.click();
                return { clicked: true };
            }
            return { clicked: false, disabled: btn ? btn.disabled : 'not found' };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_click, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print("[*] Click result:", res["result"]["result"]["value"])

        # Stream the response
        print("[*] Streaming response from Gemini in Chrome...")
        last_len = 0
        stable_count = 0
        final_text = ""

        for step in range(1, 90):
            await asyncio.sleep(2.0)
            js_read = """
            (() => {
                const stopBtn = document.querySelector('button[aria-label*="Stop"], button.stop-button');
                const bubbles = Array.from(document.querySelectorAll('message-content, .message-content, model-response'));
                if (!bubbles.length) return { isStreaming: !!stopBtn, text: "" };
                const last = bubbles[bubbles.length - 1];
                return {
                    isStreaming: !!stopBtn,
                    text: last.innerText ? last.innerText.trim() : ""
                };
            })()
            """
            await ws.send(json.dumps({"id": 100 + step, "method": "Runtime.evaluate", "params": {"expression": js_read, "returnByValue": True}}))
            res_read = json.loads(await ws.recv())
            val = res_read.get("result", {}).get("result", {}).get("value", {})
            text = val.get("text", "")
            streaming = val.get("isStreaming", False)

            if text and len(text) > 50:
                if len(text) == last_len and not streaming:
                    stable_count += 1
                    if stable_count >= 3:
                        final_text = text
                        print(f"\n[SUCCESS] Response finished! Length: {len(text)} characters.")
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-80:].replace(chr(10), ' ')}")
                last_len = len(text)
            else:
                print(f"  [Waiting for generation...] ({step*2}s)")

        if not final_text and text:
            final_text = text

        print("\n" + "="*80)
        print("🌟 OFFICIAL GEMINI (CHROME BROWSER) AI REVIEW & AUDIT REPORT:")
        print("="*80)
        print(final_text)
        print("="*80)

        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(final_text)
        print("[+] Saved to pipeline_output/gemini_chrome_official_audit.txt")

asyncio.run(send_and_stream())
