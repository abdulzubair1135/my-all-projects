import urllib.request
import json
import asyncio
import websockets

async def dump_when_finished():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Wait up to 30 seconds for completion
        for _ in range(15):
            await asyncio.sleep(2.0)
            js_busy = "(() => !!document.querySelector('div.markdown-main-panel[aria-busy=\"true\"], button[aria-label*=\"Stop\"]'))()"
            await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_busy, "returnByValue": True}}))
            is_busy = json.loads(await ws.recv())["result"]["result"]["value"]
            if not is_busy:
                break
            print("[*] Gemini still typing in Chrome...")

        js_text = """
        (() => {
            const container = document.querySelector('chat-window, .chat-container');
            if (!container) return [];
            const nodes = Array.from(container.querySelectorAll('*')).filter(el => {
                return el.children.length === 0 && el.innerText && el.innerText.trim().length > 0;
            });
            return nodes.map(n => n.innerText.trim());
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js_text, "returnByValue": True}}))
        nodes = json.loads(await ws.recv())["result"]["result"]["value"]
        
        found = False
        review_lines = []
        for n in nodes:
            if "Gemini said" in n:
                found = True
                continue
            if found:
                if "Gemini is AI and can make mistakes" in n or "Flash" in n:
                    continue
                review_lines.append(n)

        full_review = "\n".join(review_lines)
        print("=" * 80)
        print("🌟 COMPLETE OFFICIAL GEMINI AUDIT REPORT:")
        print("=" * 80)
        print(full_review)
        print("=" * 80)

        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(full_review)
        with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
            f.write(full_review)
        print("[+] Saved complete review to pipeline_output and brain artifact!")

asyncio.run(dump_when_finished())
