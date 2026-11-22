import urllib.request
import json
import asyncio
import websockets

async def click_trusted():
    with urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2) as r:
        tabs = json.loads(r.read())
    gem = next(t for t in tabs if "gemini.google.com" in t.get("url", ""))
    
    async with websockets.connect(gem["webSocketDebuggerUrl"]) as ws:
        # Get bounding box of the send button
        js_rect = """
        (() => {
            const btn = document.querySelector('button[aria-label="Send message"], gem-icon-button.send-button button');
            if (!btn) return null;
            const r = btn.getBoundingClientRect();
            return { x: r.x + r.width / 2, y: r.y + r.height / 2, disabled: btn.disabled };
        })()
        """
        await ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_rect, "returnByValue": True}}))
        res = json.loads(await ws.recv())
        pos = res["result"]["result"]["value"]
        print("[*] Send button coordinates:", pos)
        
        if pos and not pos.get("disabled"):
            x = int(pos["x"])
            y = int(pos["y"])
            
            # Dispatch trusted mouse click via CDP Input domain
            await ws.send(json.dumps({
                "id": 2,
                "method": "Input.dispatchMouseEvent",
                "params": {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1}
            }))
            await ws.recv()
            await asyncio.sleep(0.05)
            await ws.send(json.dumps({
                "id": 3,
                "method": "Input.dispatchMouseEvent",
                "params": {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1}
            }))
            await ws.recv()
            print("[*] Dispatched TRUSTED CDP mouse click at:", x, y)

        # Check editor state after click
        await asyncio.sleep(1.0)
        js_check = "(() => ({ textLen: document.querySelector('div.ql-editor')?.innerText?.length || 0 }))()"
        await ws.send(json.dumps({"id": 4, "method": "Runtime.evaluate", "params": {"expression": js_check, "returnByValue": True}}))
        check_res = json.loads(await ws.recv())
        print("[*] Editor state after click:", check_res["result"]["result"]["value"])

asyncio.run(click_trusted())
