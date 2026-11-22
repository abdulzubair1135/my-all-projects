import urllib.request
import json
import asyncio
import websockets

async def fetch():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const stop = !!document.querySelector('button[aria-label*="Stop"], button.stop-button');
            const pars = Array.from(document.querySelectorAll('p, li, h1, h2, h3, h4, h5, h6, strong')).map(e => e.innerText).filter(t => t && t.length > 5);
            return {
                isStreaming: stop,
                count: pars.length,
                allText: pars.join('\\n')
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        val = res["result"]["result"]["value"]
        print("Streaming:", val["isStreaming"])
        print("Count:", val["count"])
        lines = val["allText"].split("\n")
        idx = -1
        for i, l in enumerate(lines):
            if "Yeh raha aapke" in l:
                idx = i
                break
        if idx != -1:
            full = "\n".join(lines[idx:])
            print("Full review length:", len(full))
            print("=" * 80)
            print(full)
            print("=" * 80)
            with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
                f.write(full)
            with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
                f.write(full)
        else:
            print("Could not find start line, printing last 30 lines:")
            print("\n".join(lines[-30:]))

asyncio.run(fetch())
