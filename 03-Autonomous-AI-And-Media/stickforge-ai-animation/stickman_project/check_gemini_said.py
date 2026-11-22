import urllib.request
import json
import asyncio
import websockets

async def check_gemini_said():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const msgs = Array.from(document.querySelectorAll('message-content, .message-content, [data-test-id="model-response"], model-response, .model-response-text'));
            return {
                count: msgs.length,
                texts: msgs.map(m => m.innerText)
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(check_gemini_said())
