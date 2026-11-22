import urllib.request
import json
import asyncio
import websockets

async def dump_all_after_gemini():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const container = document.querySelector('chat-window, .chat-container');
            if (!container) return [];
            const nodes = Array.from(container.querySelectorAll('*')).filter(el => {
                return el.children.length === 0 && el.innerText && el.innerText.trim().length > 0;
            });
            return nodes.map(n => n.innerText.trim());
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        nodes = res["result"]["result"]["value"]
        
        found = False
        review_lines = []
        for n in nodes:
            if "Gemini said" in n:
                found = True
                continue
            if found:
                # Stop if we hit disclaimer at the bottom
                if "Gemini is AI and can make mistakes" in n or "Flash" in n:
                    continue
                review_lines.append(n)

        full_review = "\n".join(review_lines)
        print("=" * 80)
        print("🌟 OFFICIAL GOOGLE GEMINI AUDIT & QUALITY SCORE (FROM CHROME TAB):")
        print("=" * 80)
        print(full_review)
        print("=" * 80)

        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(full_review)
        with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
            f.write(full_review)
        print("[+] Saved complete review to pipeline_output and brain artifact!")

asyncio.run(dump_all_after_gemini())
