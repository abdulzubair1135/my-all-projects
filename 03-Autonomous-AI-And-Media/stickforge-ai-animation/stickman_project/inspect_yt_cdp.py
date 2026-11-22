import urllib.request
import json
import asyncio
import websockets

async def inspect_yt():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    yt = next(t for t in tabs if "studio.youtube.com" in t.get("url", ""))
    async with websockets.connect(yt["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const dialog = document.querySelector('ytcp-uploads-dialog');
            return {
                hasDialog: !!dialog,
                dialogHtml: dialog ? dialog.outerHTML.slice(0, 1000) : 'none',
                buttons: Array.from(document.querySelectorAll('ytcp-button, button')).map(b => ({
                    id: b.id,
                    text: b.innerText.trim(),
                    hidden: b.hasAttribute('hidden'),
                    disabled: b.getAttribute('aria-disabled')
                })).filter(b => b.text || b.id)
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(inspect_yt())
