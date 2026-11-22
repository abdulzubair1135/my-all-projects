import urllib.request
import json
import asyncio
import websockets

async def check_children_tags():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const el = document.getElementById('model-response-message-contentr_8a484fe1cb1b8056');
            if (!el) return 'none';
            return Array.from(el.children).map(c => ({
                tag: c.tagName,
                cls: c.className,
                text: c.textContent.trim()
            }));
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        val = res["result"]["result"]["value"]
        for item in val:
            print(f"[{item['tag']}] {item['text']}")

asyncio.run(check_children_tags())
