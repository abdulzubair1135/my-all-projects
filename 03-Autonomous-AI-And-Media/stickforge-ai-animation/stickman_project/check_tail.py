import urllib.request
import json
import asyncio
import websockets

async def check():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = "document.querySelector('model-response').textContent"
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        txt = res["result"]["result"]["value"]
        print("Total length:", len(txt))
        print("Tail:")
        print(txt[-400:])

asyncio.run(check())
