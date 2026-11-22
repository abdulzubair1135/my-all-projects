import urllib.request
import json
import asyncio
import websockets

async def dump_last_gemini():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const list = Array.from(document.querySelectorAll('message-content, .message-content, model-response'));
            if (!list.length) return 'none';
            // return the one with the maximum innerText length
            list.sort((a, b) => (b.innerText ? b.innerText.length : 0) - (a.innerText ? a.innerText.length : 0));
            return list[0].innerText;
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        txt = res["result"]["result"]["value"]
        print("Length:", len(txt))
        print("=" * 80)
        print(txt)
        print("=" * 80)
        with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
            f.write(txt)
        with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
            f.write(txt)

asyncio.run(dump_last_gemini())
