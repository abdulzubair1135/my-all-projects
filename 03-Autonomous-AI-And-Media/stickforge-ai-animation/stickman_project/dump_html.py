import urllib.request
import json
import asyncio
import websockets

async def dump_html():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = "document.getElementById('model-response-message-contentr_8a484fe1cb1b8056')?.innerHTML || 'null'"
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        html = res["result"]["result"]["value"]
        with open("gemini_raw_response.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Raw response HTML written! Length:", len(html))

asyncio.run(dump_html())
