import urllib.request
import json
import asyncio
import websockets

async def real_trusted_click():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"], max_size=30*1024*1024) as ws:
        # Get coordinates dynamically
        js_rect = """
        (() => {
            const b = document.querySelector('gem-icon-button.send-button');
            if (!b) return null;
            const r = b.getBoundingClientRect();
            return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_rect, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        pos = res["result"]["result"]["value"]
        print("[*] Target coordinates:", pos)

        x, y = pos["x"], pos["y"]

        # Move mouse
        await ws.send(json.dumps({"id": 2, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseMoved", "x": x, "y": y}}))
        await ws.recv()
        await asyncio.sleep(0.05)

        # Mouse press
        await ws.send(json.dumps({"id": 3, "method": "Input.dispatchMouseEvent", "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1}}))
        await ws.recv()
        await asyncio.sleep(0.05)

        # Mouse release
        await ws.send(json.dumps({"id": 4, "method": "Input.dispatchMouseEvent", "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}}))
        await ws.recv()
        print(f"[*] Dispatched real CDP trusted mouse click at ({x}, {y})!")

        # Monitor response
        print("[*] Waiting for Gemini to respond in Chrome...")
        last_len = 0
        stable_count = 0
        final_review = ""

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

            if text and len(text) > 80:
                if len(text) == last_len and not streaming:
                    stable_count += 1
                    if stable_count >= 3:
                        final_review = text
                        print(f"\n[DONE] Gemini review complete! ({len(text)} characters)")
                        break
                else:
                    stable_count = 0
                    print(f"  [Gemini Typing... {len(text)} chars]: {text[-80:].replace(chr(10), ' ')}")
                last_len = len(text)
            else:
                # Also check if text is still in editor
                js_ed = "(() => document.querySelector('div.ql-editor')?.innerText?.length || 0)()"
                await ws.send(json.dumps({"id": 200 + step, "method": "Runtime.evaluate", "params": {"expression": js_ed, "returnByValue": True}}))
                ed_len = json.loads(await ws.recv()).get("result", {}).get("result", {}).get("value", 0)
                print(f"  [Waiting... {step*2}s | Editor chars: {ed_len} | Streaming: {streaming}]")

        if not final_review and text:
            final_review = text

        print("\n" + "=" * 80)
        print("🌟 OFFICIAL GEMINI (CHROME BROWSER) AI REVIEW & AUDIT REPORT:")
        print("=" * 80)
        print(final_review)
        print("=" * 80)

        out_f = "pipeline_output/gemini_chrome_official_audit.txt"
        with open(out_f, "w", encoding="utf-8") as f:
            f.write(final_review)
        print(f"[+] Saved Gemini Audit to: {out_f}")

asyncio.run(real_trusted_click())
