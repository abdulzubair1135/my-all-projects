import urllib.request
import json
import asyncio
import websockets

async def click_gem_icon_button():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        js = """
        (() => {
            const el = document.querySelector('gem-icon-button.send-button');
            if (!el) return 'not found';
            
            // Dispatch pointerdown, pointerup, click on gem-icon-button itself
            el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true }));
            el.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, cancelable: true }));
            el.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true }));
            el.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, cancelable: true }));
            el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
            el.click();

            return 'dispatched';
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        print("Dispatch on gem-icon-button:", res["result"]["result"]["value"])

        await asyncio.sleep(1.5)
        # Check if editor cleared or bubbles appeared
        js2 = """
        (() => {
            const ed = document.querySelector('div.ql-editor');
            const stop = document.querySelector('button[aria-label*="Stop"]');
            const bubbles = document.querySelectorAll('message-content, .message-content, model-response').length;
            return {
                edLen: ed ? ed.innerText.trim().length : 0,
                isGenerating: !!stop,
                bubbles: bubbles
            };
        })()
        """
        await ws.send(json.dumps({"id": 2, "method": "Runtime.evaluate", "params": {"expression": js2, "returnByValue": True}}))
        res2 = json.loads(await ws.recv())
        print("State after click:", res2["result"]["result"]["value"])

asyncio.run(click_gem_icon_button())
