import urllib.request
import json
import asyncio
import websockets

async def check_ed_inner():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const ed = document.querySelector('div.ql-editor');
            const url = window.location.href;
            const bodyText = document.body.innerText;
            return {
                url: url,
                edHtml: ed ? ed.innerHTML : null,
                bodyHasAudit: bodyText.includes('AUDIT'),
                bodyHasVerdict: bodyText.includes('Verdict') || bodyText.includes('VERDICT') || bodyText.includes('Score')
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(check_ed_inner())
