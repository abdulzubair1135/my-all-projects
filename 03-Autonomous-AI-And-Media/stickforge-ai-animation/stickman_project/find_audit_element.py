import urllib.request
import json
import asyncio
import websockets

async def find_audit_element():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const el = Array.from(document.querySelectorAll('*')).find(e => e.innerText && e.innerText.includes('Score: 19/20') || e.innerText && e.innerText.includes('दानेदार होकर'));
            if (!el) return 'not found';
            
            // Climb up to find the full response container
            let curr = el;
            while (curr.parentElement && curr.parentElement.innerText && curr.parentElement.innerText.length < 5000 && curr.parentElement.tagName !== 'BODY') {
                curr = curr.parentElement;
            }
            return {
                tag: curr.tagName,
                cls: curr.className,
                len: curr.innerText.length,
                text: curr.innerText
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        val = res["result"]["result"]["value"]
        if isinstance(val, dict):
            print("Found container:", val["tag"], val["cls"], "Len:", val["len"])
            print("=" * 80)
            print(val["text"])
            print("=" * 80)
            with open("pipeline_output/gemini_chrome_official_audit.txt", "w", encoding="utf-8") as f:
                f.write(val["text"])
            with open(r"C:\Users\abdul\.gemini\antigravity\brain\a28b7e23-4a1d-490e-86cb-c5a75cf0dcb2\gemini_chrome_official_review.txt", "w", encoding="utf-8") as f:
                f.write(val["text"])
        else:
            print("Result:", val)

asyncio.run(find_audit_element())
