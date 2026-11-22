import urllib.request
import json
import asyncio
import websockets

async def check_dialog_buttons():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    yt = next(t for t in tabs if "studio.youtube.com" in t.get("url", ""))
    async with websockets.connect(yt["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const d = document.querySelector('ytcp-uploads-dialog');
            if (!d) return 'no dialog';
            const btns = Array.from(d.querySelectorAll('ytcp-button, button')).map(b => ({
                id: b.id,
                text: b.innerText.trim(),
                hidden: b.hasAttribute('hidden'),
                disabled: b.getAttribute('aria-disabled'),
                visible: b.offsetParent !== null,
                outer: b.outerHTML.slice(0, 150)
            }));
            return btns;
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(check_dialog_buttons())
