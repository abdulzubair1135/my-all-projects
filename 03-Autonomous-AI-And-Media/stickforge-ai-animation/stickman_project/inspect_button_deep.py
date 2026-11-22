import urllib.request
import json
import asyncio
import websockets

async def inspect_button_deep():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const el = document.querySelector('gem-icon-button.send-button');
            if (!el) return 'gem-icon-button.send-button not found';
            return {
                html: el.outerHTML,
                shadow: el.shadowRoot ? el.shadowRoot.innerHTML : null,
                children: Array.from(el.children).map(c => ({ tag: c.tagName, cls: c.className, aria: c.getAttribute('aria-label') }))
            };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print(json.dumps(res["result"]["result"]["value"], indent=2))

asyncio.run(inspect_button_deep())
