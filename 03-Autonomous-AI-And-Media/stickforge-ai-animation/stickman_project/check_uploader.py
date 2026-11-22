import urllib.request
import json
import asyncio
import websockets

async def check_uploader():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const up = document.querySelector('uploader-file-preview');
            const progress = document.querySelector('mat-progress-spinner, mat-spinner, .progress, [role="progressbar"]');
            return {
                uploaderHtml: up ? up.outerHTML : null,
                hasSpinner: !!progress,
                spinnerHtml: progress ? progress.outerHTML : null
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(check_uploader())
