import urllib.request
import json
import asyncio
import websockets

async def check():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const el = document.querySelector('uploader-file-preview, [aria-label*="goosebumps"]');
            const closeBtn = document.querySelector('button[aria-label*="close goosebumps"]');
            const sendBtn = document.querySelector('button[aria-label="Send message"], gem-icon-button.send-button button');
            return {
                preview: el ? el.outerHTML.slice(0, 300) : null,
                closeBtn: closeBtn ? closeBtn.outerHTML : null,
                sendBtnDisabled: sendBtn ? sendBtn.disabled : null
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(check())
