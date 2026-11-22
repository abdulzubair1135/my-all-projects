import urllib.request
import json
import asyncio
import websockets

async def check_md_children():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const mds = document.querySelectorAll('div.markdown, div.markdown-main-panel');
            const md = mds[mds.length - 1];
            if (!md) return { error: 'not found' };
            return {
                html: md.innerHTML,
                innerText: md.innerText
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        val = res["result"]["result"]["value"]
        print("Markdown innerText length:", len(val.get("innerText", "")))
        print(val.get("innerText", ""))

asyncio.run(check_md_children())
