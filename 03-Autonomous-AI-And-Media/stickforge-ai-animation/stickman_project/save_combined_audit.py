import urllib.request
import json
import asyncio
import websockets
import time

async def get_all_responses():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Wait up to 30s for streaming to finish
        for step in range(15):
            await asyncio.sleep(2.0)
            js_stop = '(() => !!document.querySelector("button[aria-label*=\\"Stop\\"], button.stop-button"))()'
            await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_stop, "returnByValue": True}}))
            is_generating = json.loads(await ws.recv())["result"]["result"]["value"]
            if not is_generating:
                print("[*] Gemini finished generating in Chrome!")
                break
            print(f"[*] Still generating in Chrome... ({step*2}s)")

        # Get all response containers textContent
        js_all = """
        (() => {
            const resps = Array.from(document.querySelectorAll('model-response-content, .model-response-text'));
            return resps.map(r => r.textContent.trim()).filter(t => t.length > 20);
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_all, "returnByValue": True}}))
        resps = json.loads(await ws.recv())["result"]["result"]["value"]
        print(f"Total response blocks: {len(resps)}")
        combined = "\n\n".join(resps)
        print(f"Combined review length: {len(combined)} characters")
        print("="*80)
        print(combined)
        print("="*80)
        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(combined)
        with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
            f.write(combined)
        print("[+] Successfully saved complete review!")

asyncio.run(get_all_responses())
